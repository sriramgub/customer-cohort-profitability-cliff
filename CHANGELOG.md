# Changelog

All notable changes to `customer-cohort-profitability-cliff` are documented in this file.

## [1.0.0] - 2026-12-29

### Added
- Executive README with anchored unit-economics evidence, cohort cliff diagnostics, and verification commands.
- Three Architecture Decision Records (`ADR-001` through `ADR-003`) documenting cohort-level gating, segment-specific lifetime LTV:CAC economics, and SQLite view parity.
- Hardened zero-dependency GitHub Actions CI workflow (`.github/workflows/ci.yml`), Windows `verify.bat`, and `Makefile` verification targets.

## [0.3.0] - 2026-12-29

### Added
- Deterministic metrics collector (`tools/collect_metrics.py`), README numeric sync gate (`tools/check_numbers.py`), and repository hygiene auditor (`tools/check_repo_hygiene.py`).
- Publication-grade charts (`cohort_contribution_collapse.png`, `cohort_payback_cliff.png`), architecture diagram (`docs/architecture.svg`), hero banner (`docs/banner.svg`), social preview (`assets/social-preview.png`), and CLI demo recordings (`docs/demo/demo.mp4`, `docs/demo/demo.gif`).
- Dual-published interactive GitHub Pages Explorer (`index.html`, `styles.css` at both `/` and `docs/`).

## [0.2.0] - 2026-12-29

### Added
- 79 unit, property-based, SQL parity, and CLI integration tests achieving 98.96% line coverage.
- Three reproducible FP&A experiments (`exp01` blended masking audit, `exp02` cohort fault isolation, `exp03` CAC payback sensitivity sweep).

## [0.1.0] - 2026-12-29

### Added
- Core zero-dependency Python package (`cohort_cliff`) with cohort unit-economics engine, 4 orthogonal cliff detectors, SQLite parity verifier, and CLI (`audit`, `cohorts`, `reconcile`).
