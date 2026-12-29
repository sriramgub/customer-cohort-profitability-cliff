"""Experiment 01: Compare blended portfolio KPIs vs. individual cohort cliffs."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cohort_cliff.engine import run_cohort_audit


def main() -> int:
    rep = run_cohort_audit(ROOT)
    rows = [
        {
            "cohort_id": sc.cohort_id,
            "segment": sc.segment,
            "gross_margin_pct": sc.gross_margin_pct,
            "nrr_pct": sc.nrr_pct,
            "payback_months": sc.payback_months,
            "ltv_cac_ratio": sc.ltv_cac_ratio,
            "net_contribution_usd": sc.net_contribution_usd,
        }
        for sc in rep.candidate.cohort_scorecards
    ]
    out = {
        "experiment": "exp01_blended_vs_cohort_cliffs",
        "blended_gm_pct": rep.candidate.blended_gm_pct,
        "blended_nrr_pct": rep.candidate.blended_nrr_pct,
        "blended_payback_months": rep.candidate.blended_payback_months,
        "blended_ltv_cac_ratio": rep.candidate.blended_ltv_cac_ratio,
        "cohorts": rows,
    }
    target = ROOT / "experiments" / "results" / "exp01_blended_vs_cohort_cliffs.json"
    target.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {target.relative_to(ROOT)} ({len(rows)} cohorts).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
