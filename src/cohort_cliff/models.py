"""Typed data models for cohort months, scorecards, and unit-economics faults."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class CohortMonth:
    """Single cohort-month revenue, COGS, and acquisition spend record."""

    cohort_id: str
    segment: str
    expected_lifetime_months: int
    tenure_month: int
    revenue_usd: float
    cogs_usd: float
    cac_usd: float

    @property
    def gross_profit_usd(self) -> float:
        return round(self.revenue_usd - self.cogs_usd, 2)


@dataclass(frozen=True)
class CohortScorecard:
    """Unit economics summary for one quarterly acquisition cohort."""

    cohort_id: str
    segment: str
    expected_lifetime_months: int
    tenure_months: int
    total_revenue_usd: float
    total_cogs_usd: float
    total_gross_profit_usd: float
    total_cac_usd: float
    net_contribution_usd: float
    gross_margin_pct: float
    nrr_pct: float
    payback_months: float
    ltv_usd: float
    ltv_cac_ratio: float


@dataclass(frozen=True)
class PortfolioSummary:
    """Blended portfolio summary across all cohorts for one run (v1 or v2)."""

    run_id: str
    cohort_set: str
    row_count: int
    total_revenue_usd: float
    total_gross_profit_usd: float
    total_cac_usd: float
    net_contribution_usd: float
    blended_gm_pct: float
    blended_nrr_pct: float
    blended_payback_months: float
    blended_ltv_cac_ratio: float
    cohort_scorecards: tuple[CohortScorecard, ...]


@dataclass(frozen=True)
class CohortFault:
    """Single cohort-level profitability cliff breach detected on candidate v2."""

    code: str
    severity: str
    cohort_id: str
    metric_value: float
    threshold_value: float
    detail: str


@dataclass(frozen=True)
class CohortDiffReport:
    """Complete comparison between baseline v1 and candidate v2 cohort portfolios."""

    fiscal_year: int
    baseline: PortfolioSummary
    candidate: PortfolioSummary
    faults: tuple[CohortFault, ...]
    contribution_drift_usd: float
    cac_drift_usd: float
    blended_gm_drift_pct: float
    blended_nrr_drift_pct: float
    sql_parity_drift_usd: float
    resolution_floor_pct: float

    def to_dict(self) -> dict[str, Any]:
        """Serialize report to JSON-compatible dictionary."""
        return {
            "fiscal_year": self.fiscal_year,
            "baseline": {
                "run_id": self.baseline.run_id,
                "cohort_set": self.baseline.cohort_set,
                "row_count": self.baseline.row_count,
                "total_revenue_usd": self.baseline.total_revenue_usd,
                "total_gross_profit_usd": self.baseline.total_gross_profit_usd,
                "total_cac_usd": self.baseline.total_cac_usd,
                "net_contribution_usd": self.baseline.net_contribution_usd,
                "blended_gm_pct": self.baseline.blended_gm_pct,
                "blended_nrr_pct": self.baseline.blended_nrr_pct,
                "blended_payback_months": self.baseline.blended_payback_months,
                "blended_ltv_cac_ratio": self.baseline.blended_ltv_cac_ratio,
            },
            "candidate": {
                "run_id": self.candidate.run_id,
                "cohort_set": self.candidate.cohort_set,
                "row_count": self.candidate.row_count,
                "total_revenue_usd": self.candidate.total_revenue_usd,
                "total_gross_profit_usd": self.candidate.total_gross_profit_usd,
                "total_cac_usd": self.candidate.total_cac_usd,
                "net_contribution_usd": self.candidate.net_contribution_usd,
                "blended_gm_pct": self.candidate.blended_gm_pct,
                "blended_nrr_pct": self.candidate.blended_nrr_pct,
                "blended_payback_months": self.candidate.blended_payback_months,
                "blended_ltv_cac_ratio": self.candidate.blended_ltv_cac_ratio,
            },
            "contribution_drift_usd": self.contribution_drift_usd,
            "cac_drift_usd": self.cac_drift_usd,
            "blended_gm_drift_pct": self.blended_gm_drift_pct,
            "blended_nrr_drift_pct": self.blended_nrr_drift_pct,
            "sql_parity_drift_usd": self.sql_parity_drift_usd,
            "resolution_floor_pct": self.resolution_floor_pct,
            "fault_count": len(self.faults),
            "faults": [asdict(f) for f in self.faults],
        }
