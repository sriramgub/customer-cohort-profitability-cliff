# ADR-001: Cohort-Level Profitability Cliffs Over Blended Portfolio KPIs

- **Status**: Accepted
- **Date**: 2026-12-29
- **Author**: Sriram Gubbala

## Context

In SaaS and recurring-revenue FP&A reviews, executive dashboards typically surface blended portfolio ratios: portfolio gross margin %, blended net revenue retention (NRR), blended CAC payback months, and blended LTV:CAC. When acquisition channels, pricing tiers, or onboarding costs diverge across quarterly cohorts, strong legacy cohorts mask deteriorating recent vintages.

In the FY2026 audit fixture (`data/cohorts_v1.json` vs. `data/cohorts_v2.json`), portfolio net contribution profit falls from `$1,109,760.00` to `$69,920.00` (a `-$1,039,840.00` collapse), yet every blended headline KPI remains strictly inside policy bounds:
- Blended Gross Margin: `69.00%` (policy floor: `65.00%`)
- Blended NRR: `97.50%` (policy floor: `90.00%`)
- Blended CAC Payback: `11.74m` (policy ceiling: `14.00m`)
- Blended LTV:CAC: `3.40x` (policy floor: `3.00x`)

## Decision

Evaluate profitability gates strictly at the individual quarterly cohort vintage level (`2025-Q1` through `2025-Q4`) rather than accepting blended portfolio passes. The CLI `audit` command exits with code `2` whenever any single cohort breaches one or more of the four orthogonal policy thresholds (`GROSS_MARGIN_EROSION`, `NRR_RETENTION_CLIFF`, `LTV_CAC_FLOOR_BREACH`, `CAC_PAYBACK_CLIFF`), regardless of whether blended portfolio averages remain compliant.

## Consequences

- **Positive**: Eliminates Simpson's paradox masking during quarterly board reviews and AOP budget approvals, surfacing all 4 failing vintages immediately.
- **Positive**: Gives segment owners a deterministic, machine-checkable exit gate (`exit 2` on failure, `--allow-faults` for exploratory reporting).
- **Trade-off**: Small emerging cohorts can trigger audit blocks even when total company P&L impact is modest; this is intentional and governed by explicit policy thresholds in `config/policy.json`.
