"""Unit tests for CohortPolicy configuration and cohort fixture loading."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from cohort_cliff.config import load_policy
from cohort_cliff.economics import load_cohorts
from cohort_cliff.errors import CohortValidationError, ConfigError

ROOT = Path(__file__).resolve().parents[1]


class TestConfigAndLoader(unittest.TestCase):
    def test_load_default_policy(self) -> None:
        pol = load_policy(ROOT / "config" / "policy.json")
        self.assertEqual(pol.fiscal_year, 2026)
        self.assertEqual(pol.min_gross_margin_pct, 65.0)
        self.assertEqual(pol.min_nrr_pct, 90.0)
        self.assertEqual(pol.min_ltv_cac_ratio, 3.0)
        self.assertEqual(pol.max_payback_months, 14.0)

    def test_policy_missing_raises(self) -> None:
        with self.assertRaises(ConfigError):
            load_policy(ROOT / "config" / "missing.json")

    def test_policy_invalid_json_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad.json"
            p.write_text("{bad", encoding="utf-8")
            with self.assertRaises(ConfigError):
                load_policy(p)

    def test_policy_invalid_values_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "neg.json"
            body = json.dumps({"fiscal_year": 2026, "ltv_horizon_months": 6})
            p.write_text(body, encoding="utf-8")
            with self.assertRaises(ConfigError):
                load_policy(p)

    def test_load_v1_and_v2_cohorts(self) -> None:
        n1, r1 = load_cohorts(ROOT / "data" / "cohorts_v1.json")
        n2, r2 = load_cohorts(ROOT / "data" / "cohorts_v2.json")
        self.assertIn("v1", n1)
        self.assertIn("v2", n2)
        self.assertEqual(len(r1), 48)
        self.assertEqual(len(r2), 48)

    def test_cohorts_missing_raises(self) -> None:
        with self.assertRaises(CohortValidationError):
            load_cohorts(ROOT / "data" / "missing.json")

    def test_cohorts_invalid_json_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad.json"
            p.write_text("[broken", encoding="utf-8")
            with self.assertRaises(CohortValidationError):
                load_cohorts(p)

    def test_cohorts_empty_rows_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "empty.json"
            p.write_text(json.dumps({"cohort_set": "X", "rows": []}), encoding="utf-8")
            with self.assertRaises(CohortValidationError):
                load_cohorts(p)

    def test_cohorts_invalid_month_raises(self) -> None:
        raw = json.loads((ROOT / "data" / "cohorts_v1.json").read_text(encoding="utf-8"))
        raw["rows"][0]["tenure_month"] = 13
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "m13.json"
            p.write_text(json.dumps(raw), encoding="utf-8")
            with self.assertRaises(CohortValidationError):
                load_cohorts(p)

    def test_cohorts_duplicate_key_raises(self) -> None:
        raw = json.loads((ROOT / "data" / "cohorts_v1.json").read_text(encoding="utf-8"))
        raw["rows"][1]["tenure_month"] = raw["rows"][0]["tenure_month"]
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "dup.json"
            p.write_text(json.dumps(raw), encoding="utf-8")
            with self.assertRaises(CohortValidationError):
                load_cohorts(p)


if __name__ == "__main__":
    unittest.main()
