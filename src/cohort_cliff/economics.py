"""Cohort fixture loader and unit economics calculator (GM %, NRR, Payback, LTV:CAC)."""

from __future__ import annotations

import json
from pathlib import Path

from cohort_cliff.errors import CohortValidationError
from cohort_cliff.models import CohortMonth, CohortScorecard, PortfolioSummary


def load_cohorts(path: Path) -> tuple[str, list[CohortMonth]]:
    """Load and validate a cohort-months JSON fixture."""
    if not path.exists():
        raise CohortValidationError(f"Cohort fixture not found: {path}")
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise CohortValidationError(f"Invalid JSON in {path}: {exc}") from exc

    cohort_set = str(raw.get("cohort_set", "")).strip()
    raw_rows = raw.get("rows", [])
    if not cohort_set or not isinstance(raw_rows, list) or not raw_rows:
        raise CohortValidationError("Fixture must include cohort_set and non-empty rows.")

    seen: set[tuple[str, int]] = set()
    rows: list[CohortMonth] = []
    for item in raw_rows:
        cid = str(item.get("cohort_id", "")).strip()
        seg = str(item.get("segment", "")).strip().upper()
        life = int(item.get("expected_lifetime_months", 0))
        month = int(item.get("tenure_month", 0))
        rev = round(float(item.get("revenue_usd", 0.0)), 2)
        cogs = round(float(item.get("cogs_usd", 0.0)), 2)
        cac = round(float(item.get("cac_usd", 0.0)), 2)

        if not cid or not seg or life <= 0 or not (1 <= month <= 12) or rev <= 0.0 or cogs < 0.0:
            raise CohortValidationError(f"Invalid cohort row for {cid!r} M{month}.")
        if (cid, month) in seen:
            raise CohortValidationError(f"Duplicate cohort-month ({cid}, M{month}).")
        seen.add((cid, month))
        rows.append(
            CohortMonth(
                cohort_id=cid,
                segment=seg,
                expected_lifetime_months=life,
                tenure_month=month,
                revenue_usd=rev,
                cogs_usd=cogs,
                cac_usd=cac,
            )
        )
    return cohort_set, rows


def score_cohort(cohort_id: str, rows: list[CohortMonth]) -> CohortScorecard:
    """Compute GM %, NRR %, Payback months, LTV, and LTV:CAC for one cohort."""
    ordered = sorted(rows, key=lambda r: r.tenure_month)
    n = len(ordered)
    seg = ordered[0].segment
    life_m = ordered[0].expected_lifetime_months

    tot_rev = round(sum(r.revenue_usd for r in ordered), 2)
    tot_cogs = round(sum(r.cogs_usd for r in ordered), 2)
    tot_gp = round(sum(r.gross_profit_usd for r in ordered), 2)
    tot_cac = round(sum(r.cac_usd for r in ordered), 2)
    net_contrib = round(tot_gp - tot_cac, 2)

    gm_pct = round(100.0 * tot_gp / tot_rev, 2)
    nrr_pct = round(100.0 * ordered[-1].revenue_usd / ordered[0].revenue_usd, 2)
    avg_monthly_gp = tot_gp / n
    payback = round(tot_cac / avg_monthly_gp, 2) if avg_monthly_gp > 0.0 else 0.0
    ltv = round(avg_monthly_gp * life_m, 2)
    ltv_cac = round(ltv / tot_cac, 2) if tot_cac > 0.0 else 0.0

    return CohortScorecard(
        cohort_id=cohort_id,
        segment=seg,
        expected_lifetime_months=life_m,
        tenure_months=n,
        total_revenue_usd=tot_rev,
        total_cogs_usd=tot_cogs,
        total_gross_profit_usd=tot_gp,
        total_cac_usd=tot_cac,
        net_contribution_usd=net_contrib,
        gross_margin_pct=gm_pct,
        nrr_pct=nrr_pct,
        payback_months=payback,
        ltv_usd=ltv,
        ltv_cac_ratio=ltv_cac,
    )


def score_portfolio(run_id: str, cohort_set: str, rows: list[CohortMonth]) -> PortfolioSummary:
    """Score all cohorts and blended portfolio metrics for one run."""
    by_cohort: dict[str, list[CohortMonth]] = {}
    for row in rows:
        by_cohort.setdefault(row.cohort_id, []).append(row)

    scorecards = tuple(score_cohort(cid, by_cohort[cid]) for cid in sorted(by_cohort))
    tot_rev = round(sum(s.total_revenue_usd for s in scorecards), 2)
    tot_gp = round(sum(s.total_gross_profit_usd for s in scorecards), 2)
    tot_cac = round(sum(s.total_cac_usd for s in scorecards), 2)
    net_contrib = round(tot_gp - tot_cac, 2)

    blended_gm = round(100.0 * tot_gp / tot_rev, 2)
    blended_nrr = round(sum(s.nrr_pct for s in scorecards) / len(scorecards), 2)
    avg_monthly_gp = tot_gp / 12.0
    blended_payback = round(tot_cac / avg_monthly_gp, 2) if avg_monthly_gp > 0.0 else 0.0
    total_ltv = round(sum(s.ltv_usd for s in scorecards), 2)
    blended_ltv_cac = round(total_ltv / tot_cac, 2) if tot_cac > 0.0 else 0.0

    return PortfolioSummary(
        run_id=run_id,
        cohort_set=cohort_set,
        row_count=len(rows),
        total_revenue_usd=tot_rev,
        total_gross_profit_usd=tot_gp,
        total_cac_usd=tot_cac,
        net_contribution_usd=net_contrib,
        blended_gm_pct=blended_gm,
        blended_nrr_pct=blended_nrr,
        blended_payback_months=blended_payback,
        blended_ltv_cac_ratio=blended_ltv_cac,
        cohort_scorecards=scorecards,
    )
