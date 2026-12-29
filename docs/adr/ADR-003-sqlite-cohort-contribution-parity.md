# ADR-003: SQLite Cohort Contribution Parity Verification

- **Status**: Accepted
- **Date**: 2026-12-29
- **Author**: Sriram Gubbala

## Context

In production FP&A pipelines, cohort unit economics are often modeled in Python or Excel for scenario analysis while executive BI dashboards query SQL warehouse views. Subtle rounding differences, missed CAC rows in Month 1, or mismatched aggregation grain can cause silent drift between the Python financial engine and SQL reporting tables.

## Decision

Maintain a canonical SQL schema and reporting views (`sql/cohort_cliff_schema.sql`) defining `vw_cohort_unit_economics` and `vw_blended_portfolio` in standard SQLite SQL, and execute a live in-memory reconciliation (`python3 -m cohort_cliff reconcile`) that compares every cohort's revenue, gross profit, CAC, and net contribution profit between the Python engine and SQL views.

## Consequences

- **Positive**: Proves `$0.00` reconciliation drift between the Python scoring layer and SQL BI views on every CI run.
- **Positive**: Uses Python's standard-library `sqlite3` module with zero external database dependencies, ensuring offline reproducibility on Linux, macOS, and Windows.
- **Trade-off**: SQLite lacks native `DECIMAL` arithmetic, so parity checks enforce rounding tolerance at the cent level (`$0.00` rounded drift) while preserving full floating-point precision in intermediate calculations.
