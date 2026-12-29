"""Experiment 02: Decompose net contribution profit collapse from v1 to v2."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cohort_cliff.engine import run_cohort_audit


def main() -> int:
    rep = run_cohort_audit(ROOT)
    v1_map = {s.cohort_id: s for s in rep.baseline.cohort_scorecards}
    v2_map = {s.cohort_id: s for s in rep.candidate.cohort_scorecards}
    bridge = []
    for cid in sorted(v1_map):
        b = v1_map[cid]
        c = v2_map[cid]
        bridge.append(
            {
                "cohort_id": cid,
                "v1_net_contribution_usd": b.net_contribution_usd,
                "v2_net_contribution_usd": c.net_contribution_usd,
                "contribution_delta_usd": round(
                    c.net_contribution_usd - b.net_contribution_usd, 2
                ),
                "cac_delta_usd": round(c.total_cac_usd - b.total_cac_usd, 2),
                "gp_delta_usd": round(
                    c.total_gross_profit_usd - b.total_gross_profit_usd, 2
                ),
            }
        )
    out = {
        "experiment": "exp02_contribution_collapse_bridge",
        "total_contribution_drift_usd": rep.contribution_drift_usd,
        "bridge": bridge,
    }
    target = ROOT / "experiments" / "results" / "exp02_contribution_collapse_bridge.json"
    target.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {target.relative_to(ROOT)} (drift=${rep.contribution_drift_usd:,.2f}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
