<p align="center">
  <img src="docs/banner.svg" alt="Customer Cohort Profitability Cliff Banner" width="100%">
</p>

# Customer Cohort Profitability Cliff

[![CI](https://github.com/sriramgubbala/customer-cohort-profitability-cliff/actions/workflows/ci.yml/badge.svg)](https://github.com/sriramgubbala/customer-cohort-profitability-cliff/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB.svg)](https://www.python.org/downloads/)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-stdlib%20only-2E7D32.svg)](#quick-start)
[![Tests](https://img.shields.io/badge/tests-79%20passed%20%7C%2098.96%25-6B5B8D.svg)](#verification-and-ci)
[![License: MIT](https://img.shields.io/badge/license-MIT-4A3E5E.svg)](LICENSE)

**Zero-dependency FP&A cohort unit-economics engine that catches hidden acquisition-vintage cliffs masked by compliant blended portfolio KPIs.**

Blended portfolio averages hide unit-economics deterioration until cash burn is already locked in. Across 4 quarterly acquisition cohorts (`2025-Q1` through `2025-Q4`, 48 cohort-months, discrete resolution floor `2.08%`), this engine audits candidate FY2026 cohort actuals (`data/cohorts_v2.json`) against the approved baseline (`data/cohorts_v1.json`). Even as portfolio net contribution profit collapses from **$1,109,760.00** to **$69,920.00** (a **-$1,039,840.00** cliff driven by **+$668,800.00** in incremental CAC spend, rising from **$2,532,000.00** to **$3,200,800.00**), every blended headline KPI still passes policy (`69.00%` blended gross margin, `97.50%` blended NRR, `11.74m` blended payback, and `3.40x` blended LTV:CAC). Cohort-level gating isolates all 4 orthogonal vintage breaches and verifies **$0.00** reconciliation drift against SQLite BI views.

> **Interactive Explorer**: Open the [GitHub Pages Cohort Explorer](https://sriramgubbala.github.io/customer-cohort-profitability-cliff/) (or view `docs/index.html` locally) for interactive Light/Dark cohort scorecards, charts, and CLI proof.

---

## Executive Snapshot

| Metric | Baseline (`v1`) | Candidate (`v2`) | Drift / Status | Policy Threshold |
| :--- | :---: | :---: | :---: | :---: |
| **Net Contribution Profit** | `$1,109,760.00` | `$69,920.00` | `-$1,039,840.00` (Collapse) | Positive vintage contribution |
| **Total Acquisition CAC** | `$2,532,000.00` | `$3,200,800.00` | `+$668,800.00` (+26.41%) | Controlled payback ceiling |
| **Blended Gross Margin** | `74.02%` | `69.00%` | `-5.02%` (Masks Q1 cliff) | `>= 65.00%` |
| **Blended M12 NRR** | `105.00%` | `97.50%` | `-7.50%` (Masks Q2 cliff) | `>= 90.00%` |
| **Blended LTV:CAC** | `4.73x` | `3.40x` | `-1.33x` (Masks Q3 cliff) | `>= 3.00x` |
| **SQLite View Parity Drift** | `$0.00` | `$0.00` | Exact parity (`vw_cohort_unit_economics`) | `<= $0.00` |
| **Verification Suite** | 79 tests | `98.96%` coverage | Discrete floor `2.08%` (`1/48`) | Zero failures |

---

## Visual Proof: Blended Masking vs. Cohort Cliffs

<p align="center">
  <img src="docs/charts/cohort_contribution_collapse.png" alt="Cohort Net Contribution Collapse" width="49%">
  <img src="docs/charts/cohort_payback_cliff.png" alt="Cohort CAC Payback Cliff" width="49%">
</p>

### 4 Orthogonal Cohort Cliffs Isolated in `v2`

| Cohort | Segment | Fault Code | Severity | Failing Metric vs. Policy | Net Contribution (`v2`) |
| :--- | :--- | :--- | :---: | :--- | :---: |
| `2025-Q1` | `LEGACY_DIRECT` | `GROSS_MARGIN_EROSION` | HIGH | Gross Margin `58.00%` < `65.00%` floor | `$116,000.00` |
| `2025-Q2` | `MID_MARKET` | `NRR_RETENTION_CLIFF` | CRITICAL | M12 NRR `82.00%` < `90.00%` hurdle | `$131,040.00` |
| `2025-Q3` | `SMB_PAID` | `LTV_CAC_FLOOR_BREACH` | CRITICAL | LTV:CAC `2.40x` < `3.00x` minimum | `$140,000.00` |
| `2025-Q4` | `ENTERPRISE` | `CAC_PAYBACK_CLIFF` | HIGH | CAC Payback `16.01m` > `14.00m` ceiling | `-$317,120.00` |

---

## Architecture & Demo

<p align="center">
  <img src="docs/architecture.svg" alt="Cohort Profitability Cliff Architecture" width="100%">
</p>

<p align="center">
  <img src="docs/demo/demo.gif" alt="CLI Audit Gate Demo" width="90%">
</p>

- **Deterministic Economics Layer (`src/cohort_cliff/economics.py`)**: Computes cohort-level Gross Margin %, Month-12 NRR %, monthly gross profit run-rate, CAC payback months, segment-horizon LTV, and LTV:CAC ratio without external dependencies.
- **Orthogonal Cliff Gate (`src/cohort_cliff/engine.py`)**: Evaluates each quarterly vintage independently against `config/policy.json`, returning exit code `2` on any cohort breach (`--allow-faults` overrides for exploratory reporting).
- **SQLite View Parity (`src/cohort_cliff/sql_store.py` + `sql/cohort_cliff_schema.sql`)**: Loads the cohort ledger into an in-memory SQLite database, executes `vw_cohort_unit_economics` and `vw_blended_portfolio`, and proves `$0.00` drift against Python calculations.

---

## Quick Start

Requires Python 3.11+ (zero third-party runtime packages).

```bash
# 1. Run the cohort profitability cliff gate (exits 2 when cliffs are detected)
PYTHONPATH=src python3 -m cohort_cliff audit

# 2. Print the quarterly cohort unit-economics scorecard (exits 0)
PYTHONPATH=src python3 -m cohort_cliff cohorts

# 3. Verify Python-vs-SQLite reporting view parity ($0.00 drift, exits 0)
PYTHONPATH=src python3 -m cohort_cliff reconcile
```

### Verification and CI

Run the full offline verification pipeline (unit/property tests, line coverage, lint, metrics sync, and repository hygiene):

```bash
# Linux / macOS
make verify

# Windows (PowerShell / cmd)
verify.bat
```

The CI workflow (`.github/workflows/ci.yml`) runs across Python 3.11 and 3.12 with zero `pip install` calls, validating 79 tests (`98.96%` line coverage), all 17 anchored numbers in `README.md` (`tools/check_numbers.py`), and repository hygiene (`tools/check_repo_hygiene.py`).

---

## Architecture Decision Records

- [ADR-001: Cohort-Level Profitability Cliffs Over Blended Portfolio KPIs](docs/adr/ADR-001-cohort-cliffs-over-blended-kpis.md)
- [ADR-002: Segment-Specific Lifetime LTV:CAC and Payback Gating](docs/adr/ADR-002-segment-lifetime-ltv-cac-and-payback-gating.md)
- [ADR-003: SQLite Cohort Contribution Parity Verification](docs/adr/ADR-003-sqlite-cohort-contribution-parity.md)

## Repository Layout

```text
customer-cohort-profitability-cliff/
├── config/policy.json           # Cohort GM, NRR, LTV:CAC, and Payback policy gates
├── data/                        # FY2026 baseline (v1) and candidate (v2) cohort ledgers
├── sql/cohort_cliff_schema.sql  # Canonical SQLite tables and BI reporting views
├── src/cohort_cliff/            # Zero-dependency economics engine, SQL parity, CLI
├── tests/                       # 79 unit, property, SQL parity, and CLI tests
├── experiments/                 # 3 reproducible masking, isolation, and sensitivity runs
├── tools/                       # Metrics collector, number checker, lint, hygiene, visuals
├── docs/                        # ADRs, charts, SVG diagrams, demo GIF/MP4, Pages explorer
└── .github/workflows/ci.yml     # Zero-dependency Python 3.11/3.12 CI workflow
```

## License

MIT License. See [LICENSE](LICENSE).
