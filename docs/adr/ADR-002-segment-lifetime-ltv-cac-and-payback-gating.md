# ADR-002: Segment-Specific Lifetime LTV:CAC and Payback Gating

- **Status**: Accepted
- **Date**: 2026-12-29
- **Author**: Sriram Gubbala

## Context

Applying a single flat customer lifetime assumption (such as 36 months across all channels) distorts unit economics when a portfolio spans SMB self-serve, mid-market, legacy direct, and enterprise contracts. Enterprise cohorts carry longer contract tenures (48 months) alongside higher upfront CAC, whereas SMB paid cohorts turn over faster (24 months) and require disciplined acquisition cost control.

## Decision

Store `expected_lifetime_months` directly on each cohort record (`CohortMonth`) and compute cohort unit economics using that cohort's declared lifetime horizon:
- `gross_margin_pct = total_gross_profit / total_revenue * 100`
- `nrr_pct = month_12_revenue / month_1_revenue * 100`
- `monthly_gp_run_rate = total_gross_profit / tenure_months`
- `payback_months = total_cac / monthly_gp_run_rate`
- `ltv_usd = monthly_gp_run_rate * expected_lifetime_months`
- `ltv_cac_ratio = ltv_usd / total_cac`

Classify breaches into four orthogonal fault codes with explicit severities:
- `GROSS_MARGIN_EROSION` (`HIGH`): Gross Margin < `65.00%`
- `NRR_RETENTION_CLIFF` (`CRITICAL`): M12 NRR < `90.00%`
- `LTV_CAC_FLOOR_BREACH` (`CRITICAL`): LTV:CAC < `3.00x`
- `CAC_PAYBACK_CLIFF` (`HIGH`): Payback > `14.00m`

## Consequences

- **Positive**: Accurately separates an enterprise payback cliff (`2025-Q4` at `16.01m` payback despite `3.75x` LTV:CAC) from an SMB lifetime-value collapse (`2025-Q3` at `2.40x` LTV:CAC despite `10.00m` payback).
- **Positive**: Keeps all formulas transparent, deterministic, and easily auditable against standard SaaS unit-economics spreadsheets.
- **Trade-off**: Requires finance and RevOps to maintain defensible segment lifetime assumptions in the source cohort ledger.
