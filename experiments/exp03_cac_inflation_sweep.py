"""Experiment 03: Sweep CAC inflation (+0% to +40%) on baseline v1 payback and LTV:CAC."""

from __future__ import annotations

import json
import sys
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cohort_cliff.economics import load_cohorts, score_portfolio


def main() -> int:
    name, v1_rows = load_cohorts(ROOT / "data" / "cohorts_v1.json")
    sweep = []
    for mult in (1.0, 1.1, 1.2, 1.3, 1.4):
        mod = [
            replace(r, cac_usd=round(r.cac_usd * mult, 2)) if r.cac_usd > 0 else r
            for r in v1_rows
        ]
        s = score_portfolio(f"cac_{int(mult * 100)}", name, mod)
        sweep.append(
            {
                "cac_multiplier": mult,
                "total_cac_usd": s.total_cac_usd,
                "net_contribution_usd": s.net_contribution_usd,
                "blended_payback_months": s.blended_payback_months,
                "blended_ltv_cac_ratio": s.blended_ltv_cac_ratio,
            }
        )
    out = {"experiment": "exp03_cac_inflation_sweep", "sweep": sweep}
    target = ROOT / "experiments" / "results" / "exp03_cac_inflation_sweep.json"
    target.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {target.relative_to(ROOT)} ({len(sweep)} CAC scenarios).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
