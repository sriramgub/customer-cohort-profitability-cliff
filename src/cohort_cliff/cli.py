"""Command-line interface for customer-cohort-profitability-cliff."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from cohort_cliff.engine import run_cohort_audit


def _default_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _print_audit(d: dict[str, object]) -> None:
    b = d["baseline"]
    c = d["candidate"]
    assert isinstance(b, dict) and isinstance(c, dict)
    print(f"Customer Cohort Profitability Cliff Audit (FY{d['fiscal_year']})")
    print("=" * 76)
    print(
        f"Net Contribution : ${b['net_contribution_usd']:,.2f} (v1) -> "
        f"${c['net_contribution_usd']:,.2f} (v2) | Drift: {d['contribution_drift_usd']:+,.2f}"
    )
    print(
        f"Total CAC Spend  : ${b['total_cac_usd']:,.2f} (v1) -> "
        f"${c['total_cac_usd']:,.2f} (v2) | Drift: {d['cac_drift_usd']:+,.2f}"
    )
    print(
        f"Blended GM %     : {b['blended_gm_pct']:.2f}% (v1) -> "
        f"{c['blended_gm_pct']:.2f}% (v2) | Drift: {d['blended_gm_drift_pct']:+.2f}%"
    )
    print(
        f"Blended NRR %    : {b['blended_nrr_pct']:.2f}% (v1) -> "
        f"{c['blended_nrr_pct']:.2f}% (v2) | Drift: {d['blended_nrr_drift_pct']:+.2f}%"
    )
    print(
        f"Blended LTV:CAC  : {b['blended_ltv_cac_ratio']:.2f}x (v1) -> "
        f"{c['blended_ltv_cac_ratio']:.2f}x (v2) | SQL Parity Drift: "
        f"${d['sql_parity_drift_usd']:.2f}"
    )
    print("-" * 76)
    faults = d["faults"]
    assert isinstance(faults, list)
    print(f"Detected Cohort Profitability Cliffs ({len(faults)}):")
    for idx, f in enumerate(faults, start=1):
        print(f"  {idx}. [{f['code']}] ({f['severity']}) {f['cohort_id']}: {f['detail']}")


def _print_cohorts(report) -> None:
    print(f"FY{report.fiscal_year} Quarterly Cohort Unit Economics (Candidate v2)")
    print("=" * 86)
    print(
        f"{'Cohort':<9} {'Segment':<14} {'GM %':>7} {'NRR %':>8} "
        f"{'Payback':>9} {'LTV:CAC':>9} {'Net Contrib ($)':>17}"
    )
    print("-" * 86)
    for sc in report.candidate.cohort_scorecards:
        print(
            f"{sc.cohort_id:<9} {sc.segment:<14} {sc.gross_margin_pct:>6.2f}% "
            f"{sc.nrr_pct:>7.2f}% {sc.payback_months:>7.2f}m "
            f"{sc.ltv_cac_ratio:>8.2f}x ${sc.net_contribution_usd:>15,.2f}"
        )
    print("-" * 86)
    c = report.candidate
    print(
        f"{'BLENDED':<9} {'PORTFOLIO':<14} {c.blended_gm_pct:>6.2f}% "
        f"{c.blended_nrr_pct:>7.2f}% {c.blended_payback_months:>7.2f}m "
        f"{c.blended_ltv_cac_ratio:>8.2f}x ${c.net_contribution_usd:>15,.2f}"
    )


def _print_reconcile(report) -> None:
    print(f"FY{report.fiscal_year} SQLite Cohort Contribution Parity Check")
    print("=" * 78)
    for label, s in (("Baseline v1", report.baseline), ("Candidate v2", report.candidate)):
        print(
            f"{label:<13} | GP: ${s.total_gross_profit_usd:>12,.2f} "
            f"- CAC: ${s.total_cac_usd:>12,.2f} = Net: ${s.net_contribution_usd:>12,.2f}"
        )
    print("-" * 78)
    print(
        f"SQLite View Parity Drift (vw_cohort_unit_economics): "
        f"${report.sql_parity_drift_usd:.2f}"
    )


def build_parser() -> argparse.ArgumentParser:
    """Create CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="cohort-cliff",
        description="Customer cohort unit economics & profitability cliff auditor.",
    )
    parser.add_argument("--root", type=Path, default=_default_root(), help="Repository root path")
    sub = parser.add_subparsers(dest="command", required=True)

    p_audit = sub.add_parser(
        "audit", help="Run cohort profitability cliff audit gate (exits 2 on breaches)"
    )
    p_audit.add_argument(
        "--allow-faults", action="store_true", help="Exit 0 even when breaches exist"
    )
    p_audit.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output")

    sub.add_parser("cohorts", help="Print cohort-by-cohort GM, NRR, Payback, and LTV:CAC table")
    sub.add_parser("reconcile", help="Verify SQLite cohort contribution parity")
    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint."""
    args = build_parser().parse_args(argv)
    report = run_cohort_audit(args.root)

    if args.command == "audit":
        payload = report.to_dict()
        if args.as_json:
            print(json.dumps(payload, indent=2))
        else:
            _print_audit(payload)
        if report.faults and not args.allow_faults:
            return 2
        return 0

    if args.command == "cohorts":
        _print_cohorts(report)
        return 0

    if args.command == "reconcile":
        _print_reconcile(report)
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
