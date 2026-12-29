"""SQLite persistence and relational view contribution parity verification."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from cohort_cliff.models import CohortFault, CohortMonth, PortfolioSummary


def persist_and_verify(
    schema_path: Path,
    baseline: PortfolioSummary,
    candidate: PortfolioSummary,
    v1_rows: list[CohortMonth],
    v2_rows: list[CohortMonth],
    faults: list[CohortFault],
) -> float:
    """Persist cohort rows and faults into in-memory SQLite and verify view parity."""
    conn = sqlite3.connect(":memory:")
    try:
        conn.executescript(schema_path.read_text(encoding="utf-8"))

        for run_id, rows in ((baseline.run_id, v1_rows), (candidate.run_id, v2_rows)):
            conn.executemany(
                """
                INSERT INTO cohort_months (
                    run_id, cohort_id, segment, tenure_month,
                    revenue_usd, cogs_usd, gross_profit_usd, cac_usd
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        run_id,
                        r.cohort_id,
                        r.segment,
                        r.tenure_month,
                        r.revenue_usd,
                        r.cogs_usd,
                        r.gross_profit_usd,
                        r.cac_usd,
                    )
                    for r in rows
                ],
            )

        conn.executemany(
            """
            INSERT INTO cohort_faults (
                code, severity, cohort_id, metric_value, threshold_value, detail
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            [
                (f.code, f.severity, f.cohort_id, f.metric_value, f.threshold_value, f.detail)
                for f in faults
            ],
        )

        max_drift = 0.0
        by_run = {baseline.run_id: baseline, candidate.run_id: candidate}
        cur = conn.execute(
            """
            SELECT run_id, total_revenue_usd, total_gross_profit_usd,
                   total_cac_usd, net_contribution_usd
            FROM vw_blended_portfolio
            """
        )
        for run_id, sql_rev, sql_gp, sql_cac, sql_contrib in cur.fetchall():
            s = by_run[run_id]
            max_drift = max(
                max_drift,
                round(abs(float(sql_rev) - s.total_revenue_usd), 2),
                round(abs(float(sql_gp) - s.total_gross_profit_usd), 2),
                round(abs(float(sql_cac) - s.total_cac_usd), 2),
                round(abs(float(sql_contrib) - s.net_contribution_usd), 2),
            )

        cur = conn.execute(
            """
            SELECT run_id, cohort_id, net_contribution_usd
            FROM vw_cohort_unit_economics
            """
        )
        for run_id, cid, sql_contrib in cur.fetchall():
            sc = next(c for c in by_run[run_id].cohort_scorecards if c.cohort_id == cid)
            max_drift = max(
                max_drift,
                round(abs(float(sql_contrib) - sc.net_contribution_usd), 2),
            )

        return round(max_drift, 2)
    finally:
        conn.close()
