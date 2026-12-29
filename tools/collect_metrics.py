"""Collect deterministic cohort cliff audit metrics into docs/metrics.json."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cohort_cliff.engine import run_cohort_audit


def main() -> int:
    subprocess.run(
        [sys.executable, "tools/run_tests.py"],
        cwd=str(ROOT),
        check=True,
        stdout=subprocess.DEVNULL,
    )
    cov = json.loads((ROOT / "coverage.json").read_text(encoding="utf-8"))["totals"]
    rep = run_cohort_audit(ROOT)
    by_c = {s.cohort_id: s for s in rep.candidate.cohort_scorecards}

    payload = {
        "project": "customer-cohort-profitability-cliff",
        "fiscal_year": rep.fiscal_year,
        "tests_passed": int(cov["tests_total"]),
        "line_coverage_pct": float(cov["percent_covered"]),
        "row_count": rep.baseline.row_count,
        "v1_net_contribution_usd": rep.baseline.net_contribution_usd,
        "v2_net_contribution_usd": rep.candidate.net_contribution_usd,
        "contribution_drift_usd": rep.contribution_drift_usd,
        "v1_total_cac_usd": rep.baseline.total_cac_usd,
        "v2_total_cac_usd": rep.candidate.total_cac_usd,
        "cac_drift_usd": rep.cac_drift_usd,
        "v1_blended_gm_pct": rep.baseline.blended_gm_pct,
        "v2_blended_gm_pct": rep.candidate.blended_gm_pct,
        "v1_blended_nrr_pct": rep.baseline.blended_nrr_pct,
        "v2_blended_nrr_pct": rep.candidate.blended_nrr_pct,
        "v2_blended_ltv_cac_ratio": rep.candidate.blended_ltv_cac_ratio,
        "q1_gm_pct": by_c["2025-Q1"].gross_margin_pct,
        "q2_nrr_pct": by_c["2025-Q2"].nrr_pct,
        "q3_ltv_cac_ratio": by_c["2025-Q3"].ltv_cac_ratio,
        "q4_payback_months": by_c["2025-Q4"].payback_months,
        "sql_parity_drift_usd": rep.sql_parity_drift_usd,
        "resolution_floor_pct": rep.resolution_floor_pct,
        "fault_count": len(rep.faults),
    }

    (ROOT / "docs" / "metrics.json").write_text(
        json.dumps(payload, indent=2) + "\n", encoding="utf-8"
    )
    for temp in (ROOT / "junit.xml", ROOT / "coverage.json"):
        if temp.exists():
            temp.unlink()
    print(f"Wrote docs/metrics.json ({len(payload)} keys).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
