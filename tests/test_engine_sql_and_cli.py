"""Integration tests for cohort audit engine, SQLite parity, and CLI."""

from __future__ import annotations

import contextlib
import io
import json
import unittest
from pathlib import Path

from cohort_cliff.cli import main as cli_main
from cohort_cliff.engine import run_cohort_audit

ROOT = Path(__file__).resolve().parents[1]


class TestEngineSqlAndCli(unittest.TestCase):
    def test_v1_vs_v2_exact_headline_metrics(self) -> None:
        rep = run_cohort_audit(ROOT)
        self.assertEqual(rep.fiscal_year, 2026)
        self.assertEqual(rep.baseline.net_contribution_usd, 1109760.0)
        self.assertEqual(rep.candidate.net_contribution_usd, 69920.0)
        self.assertEqual(rep.contribution_drift_usd, -1039840.0)
        self.assertEqual(rep.baseline.total_cac_usd, 2532000.0)
        self.assertEqual(rep.candidate.total_cac_usd, 3200800.0)
        self.assertEqual(rep.cac_drift_usd, 668800.0)
        self.assertEqual(rep.baseline.blended_gm_pct, 74.02)
        self.assertEqual(rep.candidate.blended_gm_pct, 69.0)
        self.assertEqual(rep.baseline.blended_nrr_pct, 105.0)
        self.assertEqual(rep.candidate.blended_nrr_pct, 97.5)
        self.assertEqual(rep.baseline.blended_ltv_cac_ratio, 4.73)
        self.assertEqual(rep.candidate.blended_ltv_cac_ratio, 3.4)
        self.assertEqual(rep.sql_parity_drift_usd, 0.0)
        self.assertEqual(rep.resolution_floor_pct, 2.08)

    def test_exact_four_orthogonal_cohort_cliffs(self) -> None:
        rep = run_cohort_audit(ROOT)
        self.assertEqual(len(rep.faults), 4)
        by_cohort = {f.cohort_id: f.code for f in rep.faults}
        self.assertEqual(
            by_cohort,
            {
                "2025-Q1": "GROSS_MARGIN_EROSION",
                "2025-Q2": "NRR_RETENTION_CLIFF",
                "2025-Q3": "LTV_CAC_FLOOR_BREACH",
                "2025-Q4": "CAC_PAYBACK_CLIFF",
            },
        )

    def test_clean_v1_vs_v1_has_zero_faults(self) -> None:
        v1 = ROOT / "data" / "cohorts_v1.json"
        rep = run_cohort_audit(ROOT, v1_path=v1, v2_path=v1)
        self.assertEqual(len(rep.faults), 0)
        self.assertEqual(rep.contribution_drift_usd, 0.0)
        self.assertEqual(rep.sql_parity_drift_usd, 0.0)

    def test_cli_audit_exits_2_by_default(self) -> None:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = cli_main(["--root", str(ROOT), "audit"])
        self.assertEqual(code, 2)
        out = buf.getvalue()
        self.assertIn("GROSS_MARGIN_EROSION", out)
        self.assertIn("CAC_PAYBACK_CLIFF", out)

    def test_cli_audit_allow_faults_json(self) -> None:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = cli_main(["--root", str(ROOT), "audit", "--allow-faults", "--json"])
        self.assertEqual(code, 0)
        parsed = json.loads(buf.getvalue())
        self.assertEqual(parsed["fault_count"], 4)
        self.assertEqual(parsed["contribution_drift_usd"], -1039840.0)

    def test_cli_cohorts_and_reconcile(self) -> None:
        buf_c = io.StringIO()
        with contextlib.redirect_stdout(buf_c):
            c_c = cli_main(["--root", str(ROOT), "cohorts"])
        self.assertEqual(c_c, 0)
        self.assertIn("BLENDED", buf_c.getvalue())

        buf_r = io.StringIO()
        with contextlib.redirect_stdout(buf_r):
            c_r = cli_main(["--root", str(ROOT), "reconcile"])
        self.assertEqual(c_r, 0)
        self.assertIn("SQLite View Parity Drift", buf_r.getvalue())


if __name__ == "__main__":
    unittest.main()
