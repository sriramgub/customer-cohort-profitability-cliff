"""Verify that every quantitative claim in README.md matches docs/metrics.json."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
METRICS_PATH = ROOT / "docs" / "metrics.json"
README_PATH = ROOT / "README.md"


def main() -> int:
    if not METRICS_PATH.exists():
        print("FAIL: docs/metrics.json not found.")
        return 1
    if not README_PATH.exists():
        print("FAIL: README.md not found.")
        return 1

    m = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    readme = README_PATH.read_text(encoding="utf-8")

    required_tokens = [
        f"{m['tests_passed']} tests",
        f"{m['line_coverage_pct']:.2f}%",
        f"${m['v1_net_contribution_usd']:,.2f}",
        f"${m['v2_net_contribution_usd']:,.2f}",
        f"${abs(m['contribution_drift_usd']):,.2f}",
        f"${m['v1_total_cac_usd']:,.2f}",
        f"${m['v2_total_cac_usd']:,.2f}",
        f"${m['cac_drift_usd']:,.2f}",
        f"{m['v2_blended_gm_pct']:.2f}%",
        f"{m['v2_blended_nrr_pct']:.2f}%",
        f"{m['v2_blended_ltv_cac_ratio']:.2f}x",
        f"{m['q1_gm_pct']:.2f}%",
        f"{m['q2_nrr_pct']:.2f}%",
        f"{m['q3_ltv_cac_ratio']:.2f}x",
        f"{m['q4_payback_months']:.2f}m",
        f"${m['sql_parity_drift_usd']:.2f}",
        f"{m['resolution_floor_pct']:.2f}%",
    ]

    missing = [tok for tok in required_tokens if tok not in readme]
    if missing:
        print("FAIL: README.md is missing or out-of-sync with docs/metrics.json tokens:")
        for tok in missing:
            print(f"  - {tok}")
        return 1

    print(f"PASS: all {len(required_tokens)} anchored metrics verified in README.md.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
