"""Parametrized 60-case cohort-month conservation and tenure matrix."""

from __future__ import annotations

import unittest
from pathlib import Path

from cohort_cliff.economics import load_cohorts, score_portfolio

ROOT = Path(__file__).resolve().parents[1]


def _make_row_test(idx: int):
    def test_fn(self: unittest.TestCase) -> None:
        r1 = self.v1_rows[idx]
        r2 = self.v2_rows[idx]
        self.assertEqual(r1.cohort_id, r2.cohort_id)
        self.assertEqual(r1.tenure_month, r2.tenure_month)
        self.assertEqual(round(r1.revenue_usd - r1.cogs_usd, 2), r1.gross_profit_usd)
        self.assertEqual(round(r2.revenue_usd - r2.cogs_usd, 2), r2.gross_profit_usd)
        if r1.tenure_month > 1:
            self.assertEqual(r1.cac_usd, 0.0)
            self.assertEqual(r2.cac_usd, 0.0)

    return test_fn


def _make_month_test(m: int):
    def test_fn(self: unittest.TestCase) -> None:
        v1_m = [r for r in self.v1_rows if r.tenure_month == m]
        v2_m = [r for r in self.v2_rows if r.tenure_month == m]
        self.assertEqual(len(v1_m), 4)
        self.assertEqual(len(v2_m), 4)

    return test_fn


class TestCohortMatrix(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        n1, cls.v1_rows = load_cohorts(ROOT / "data" / "cohorts_v1.json")
        n2, cls.v2_rows = load_cohorts(ROOT / "data" / "cohorts_v2.json")
        cls.v1_sum = score_portfolio("v1", n1, cls.v1_rows)
        cls.v2_sum = score_portfolio("v2", n2, cls.v2_rows)


for _i in range(48):
    setattr(TestCohortMatrix, f"test_row_{_i:02d}_gp_conservation", _make_row_test(_i))

for _m in range(1, 13):
    setattr(TestCohortMatrix, f"test_tenure_month_{_m:02d}_completeness", _make_month_test(_m))


if __name__ == "__main__":
    unittest.main()
