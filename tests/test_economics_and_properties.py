"""Unit and property tests for cohort unit economics math."""

from __future__ import annotations

import unittest

from cohort_cliff.economics import score_cohort
from cohort_cliff.models import CohortMonth


class TestEconomicsAndProperties(unittest.TestCase):
    def test_flat_cohort_exact_gm_payback_and_ltv_cac(self) -> None:
        rows = [
            CohortMonth("C1", "SMB", 36, m, 100000.0, 25000.0, 750000.0 if m == 1 else 0.0)
            for m in range(1, 13)
        ]
        sc = score_cohort("C1", rows)
        self.assertEqual(sc.gross_margin_pct, 75.0)
        self.assertEqual(sc.nrr_pct, 100.0)
        self.assertEqual(sc.payback_months, 10.0)
        self.assertEqual(sc.ltv_cac_ratio, 3.6)
        self.assertEqual(sc.net_contribution_usd, 150000.0)

    def test_expanding_cohort_has_nrr_above_100(self) -> None:
        rows = [
            CohortMonth(
                "C2",
                "ENT",
                48,
                m,
                100000.0 + (m - 1) * 1000.0,
                20000.0,
                800000.0 if m == 1 else 0.0,
            )
            for m in range(1, 13)
        ]
        sc = score_cohort("C2", rows)
        self.assertEqual(sc.nrr_pct, 111.0)
        self.assertGreater(sc.ltv_cac_ratio, 3.0)

    def test_property_higher_cac_increases_payback_and_lowers_ltv_cac(self) -> None:
        for cac_low, cac_high in ((400000.0, 600000.0), (500000.0, 900000.0)):
            with self.subTest(cac_low=cac_low, cac_high=cac_high):
                r_low = [
                    CohortMonth("A", "S", 36, m, 100000.0, 30000.0, cac_low if m == 1 else 0.0)
                    for m in range(1, 13)
                ]
                r_high = [
                    CohortMonth("B", "S", 36, m, 100000.0, 30000.0, cac_high if m == 1 else 0.0)
                    for m in range(1, 13)
                ]
                s_low = score_cohort("A", r_low)
                s_high = score_cohort("B", r_high)
                self.assertLess(s_low.payback_months, s_high.payback_months)
                self.assertGreater(s_low.ltv_cac_ratio, s_high.ltv_cac_ratio)


if __name__ == "__main__":
    unittest.main()
