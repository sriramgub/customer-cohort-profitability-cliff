"""Cohort profitability cliff gate engine evaluating GM, NRR, LTV:CAC, and Payback."""

from __future__ import annotations

from pathlib import Path

from cohort_cliff.config import CohortPolicy, load_policy
from cohort_cliff.economics import load_cohorts, score_portfolio
from cohort_cliff.models import CohortDiffReport, CohortFault, PortfolioSummary
from cohort_cliff.sql_store import persist_and_verify


def _evaluate_faults(candidate: PortfolioSummary, policy: CohortPolicy) -> list[CohortFault]:
    """Evaluate all four cohort unit-economics hurdles on candidate v2."""
    faults: list[CohortFault] = []
    for sc in candidate.cohort_scorecards:
        if sc.gross_margin_pct < policy.min_gross_margin_pct:
            faults.append(
                CohortFault(
                    code="GROSS_MARGIN_EROSION",
                    severity="HIGH",
                    cohort_id=sc.cohort_id,
                    metric_value=sc.gross_margin_pct,
                    threshold_value=policy.min_gross_margin_pct,
                    detail=(
                        f"{sc.cohort_id} ({sc.segment}) Gross Margin {sc.gross_margin_pct:.2f}% "
                        f"falls below {policy.min_gross_margin_pct:.2f}% floor."
                    ),
                )
            )
        if sc.nrr_pct < policy.min_nrr_pct:
            faults.append(
                CohortFault(
                    code="NRR_RETENTION_CLIFF",
                    severity="CRITICAL",
                    cohort_id=sc.cohort_id,
                    metric_value=sc.nrr_pct,
                    threshold_value=policy.min_nrr_pct,
                    detail=(
                        f"{sc.cohort_id} ({sc.segment}) M12 NRR {sc.nrr_pct:.2f}% drops below "
                        f"{policy.min_nrr_pct:.2f}% retention hurdle."
                    ),
                )
            )
        if sc.ltv_cac_ratio < policy.min_ltv_cac_ratio:
            faults.append(
                CohortFault(
                    code="LTV_CAC_FLOOR_BREACH",
                    severity="CRITICAL",
                    cohort_id=sc.cohort_id,
                    metric_value=sc.ltv_cac_ratio,
                    threshold_value=policy.min_ltv_cac_ratio,
                    detail=(
                        f"{sc.cohort_id} ({sc.segment}) LTV:CAC {sc.ltv_cac_ratio:.2f}x breaches "
                        f"{policy.min_ltv_cac_ratio:.2f}x minimum hurdle."
                    ),
                )
            )
        if sc.payback_months > policy.max_payback_months:
            faults.append(
                CohortFault(
                    code="CAC_PAYBACK_CLIFF",
                    severity="HIGH",
                    cohort_id=sc.cohort_id,
                    metric_value=sc.payback_months,
                    threshold_value=policy.max_payback_months,
                    detail=(
                        f"{sc.cohort_id} ({sc.segment}) CAC Payback {sc.payback_months:.2f}m "
                        f"exceeds {policy.max_payback_months:.2f}m policy ceiling."
                    ),
                )
            )
    return faults


def run_cohort_audit(
    repo_root: Path,
    v1_path: Path | None = None,
    v2_path: Path | None = None,
    policy_path: Path | None = None,
) -> CohortDiffReport:
    """Execute full baseline-vs-candidate cohort audit and SQLite reconciliation."""
    pol_file = policy_path or (repo_root / "config" / "policy.json")
    v1_file = v1_path or (repo_root / "data" / "cohorts_v1.json")
    v2_file = v2_path or (repo_root / "data" / "cohorts_v2.json")
    schema_file = repo_root / "sql" / "cohort_cliff_schema.sql"

    policy = load_policy(pol_file)
    v1_name, v1_rows = load_cohorts(v1_file)
    v2_name, v2_rows = load_cohorts(v2_file)

    baseline = score_portfolio("v1", v1_name, v1_rows)
    candidate = score_portfolio("v2", v2_name, v2_rows)
    faults = _evaluate_faults(candidate, policy)

    sql_drift = persist_and_verify(
        schema_path=schema_file,
        baseline=baseline,
        candidate=candidate,
        v1_rows=v1_rows,
        v2_rows=v2_rows,
        faults=faults,
    )

    contrib_drift = round(candidate.net_contribution_usd - baseline.net_contribution_usd, 2)
    cac_drift = round(candidate.total_cac_usd - baseline.total_cac_usd, 2)
    gm_drift = round(candidate.blended_gm_pct - baseline.blended_gm_pct, 2)
    nrr_drift = round(candidate.blended_nrr_pct - baseline.blended_nrr_pct, 2)
    res_floor = round(100.0 / len(v1_rows), 2)

    return CohortDiffReport(
        fiscal_year=policy.fiscal_year,
        baseline=baseline,
        candidate=candidate,
        faults=tuple(faults),
        contribution_drift_usd=contrib_drift,
        cac_drift_usd=cac_drift,
        blended_gm_drift_pct=gm_drift,
        blended_nrr_drift_pct=nrr_drift,
        sql_parity_drift_usd=sql_drift,
        resolution_floor_pct=res_floor,
    )
