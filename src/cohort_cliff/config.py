"""Policy loader for cohort gross margin, NRR, LTV:CAC, and payback thresholds."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from cohort_cliff.errors import ConfigError


@dataclass(frozen=True)
class CohortPolicy:
    """Corporate unit-economics hurdles for quarterly acquisition cohorts."""

    fiscal_year: int
    ltv_horizon_months: int
    min_gross_margin_pct: float
    min_nrr_pct: float
    min_ltv_cac_ratio: float
    max_payback_months: float
    sql_tolerance_usd: float


def load_policy(path: Path) -> CohortPolicy:
    """Load and validate CohortPolicy from JSON."""
    if not path.exists():
        raise ConfigError(f"Policy file not found: {path}")
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ConfigError(f"Invalid JSON in {path}: {exc}") from exc

    fy = int(raw.get("fiscal_year", 0))
    horizon = int(raw.get("ltv_horizon_months", 0))
    min_gm = float(raw.get("min_gross_margin_pct", -1.0))
    min_nrr = float(raw.get("min_nrr_pct", -1.0))
    min_ltv_cac = float(raw.get("min_ltv_cac_ratio", -1.0))
    max_payback = float(raw.get("max_payback_months", -1.0))
    sql_tol = float(raw.get("sql_tolerance_usd", -1.0))

    if (
        fy < 2000
        or horizon < 12
        or min_gm <= 0.0
        or min_nrr <= 0.0
        or min_ltv_cac <= 0.0
        or max_payback <= 0.0
        or sql_tol < 0.0
    ):
        raise ConfigError("Invalid threshold values in policy.json.")

    return CohortPolicy(
        fiscal_year=fy,
        ltv_horizon_months=horizon,
        min_gross_margin_pct=min_gm,
        min_nrr_pct=min_nrr,
        min_ltv_cac_ratio=min_ltv_cac,
        max_payback_months=max_payback,
        sql_tolerance_usd=sql_tol,
    )
