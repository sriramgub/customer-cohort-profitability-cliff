"""Render Dusty Lavender banner SVG, architecture SVG, charts, and social preview."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]

PLUM_INK = "#262033"
LAVENDER = "#5A4A78"
PERIWINKLE = "#8E7EB0"
MIST = "#F5F2FA"
LILAC_BG = "#FAF8FD"
ALERT_ROSE = "#A83B54"


def _write_banner_svg(m: dict[str, object]) -> None:
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 280" width="1200" height="280">
  <defs>
    <linearGradient id="lavBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#262033"/>
      <stop offset="55%" stop-color="#44375C"/>
      <stop offset="100%" stop-color="#6F5E8E"/>
    </linearGradient>
    <radialGradient id="lavGlow" cx="84%" cy="22%" r="48%">
      <stop offset="0%" stop-color="#DFD4F2" stop-opacity="0.30"/>
      <stop offset="100%" stop-color="#DFD4F2" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="1200" height="280" rx="18" fill="url(#lavBg)"/>
  <rect width="1200" height="280" rx="18" fill="url(#lavGlow)"/>
  <rect x="28" y="28" width="1144" height="224" rx="14" fill="none" stroke="#DFD4F2" stroke-opacity="0.28" stroke-width="1.2"/>
  <text x="58" y="76" fill="#DFD4F2" font-family="Georgia, serif" font-size="14" letter-spacing="3">COMMERCIAL FP&amp;A UNIT ECONOMICS  |  FY2026</text>
  <text x="58" y="132" fill="#FAF8FD" font-family="Georgia, serif" font-size="44" font-weight="700">customer-cohort-profitability-cliff</text>
  <text x="58" y="170" fill="#E6DFF2" font-family="Helvetica, Arial, sans-serif" font-size="18">Quarterly Cohort Gross Margin, NRR Cliff, CAC Payback, LTV:CAC Hurdle, and SQLite Parity</text>
  <g transform="translate(58, 198)">
    <rect width="260" height="36" rx="8" fill="#FAF8FD" fill-opacity="0.14"/>
    <text x="16" y="23" fill="#FAF8FD" font-family="Helvetica, Arial, sans-serif" font-size="14" font-weight="600">Contrib Drift: -${abs(m['contribution_drift_usd']):,.2f}</text>
  </g>
  <g transform="translate(335, 198)">
    <rect width="235" height="36" rx="8" fill="#FAF8FD" fill-opacity="0.14"/>
    <text x="16" y="23" fill="#FAF8FD" font-family="Helvetica, Arial, sans-serif" font-size="14" font-weight="600">CAC Drift: +${m['cac_drift_usd']:,.2f}</text>
  </g>
  <g transform="translate(587, 198)">
    <rect width="215" height="36" rx="8" fill="#FAF8FD" fill-opacity="0.14"/>
    <text x="16" y="23" fill="#FAF8FD" font-family="Helvetica, Arial, sans-serif" font-size="14" font-weight="600">SQLite Parity: ${m['sql_parity_drift_usd']:.2f}</text>
  </g>
  <g transform="translate(819, 198)">
    <rect width="215" height="36" rx="8" fill="#FAF8FD" fill-opacity="0.14"/>
    <text x="16" y="23" fill="#FAF8FD" font-family="Helvetica, Arial, sans-serif" font-size="14" font-weight="600">{m['tests_passed']} Tests | {m['line_coverage_pct']:.2f}% Cov</text>
  </g>
</svg>
"""
    (ROOT / "docs" / "banner.svg").write_text(svg, encoding="utf-8")


def _write_architecture_svg() -> None:
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 310" width="1120" height="310">
  <rect width="1120" height="310" rx="16" fill="#FAF8FD" stroke="#CFC4E3" stroke-width="1.5"/>
  <text x="36" y="42" fill="#262033" font-family="Georgia, serif" font-size="22" font-weight="700">Customer Cohort Profitability Cliff Architecture</text>
  <text x="36" y="64" fill="#5A4A78" font-family="Helvetica, Arial, sans-serif" font-size="13">Zero-dependency Python 3.11 stdlib pipeline exposing cohort-level unit economics cliffs masked by blended KPIs</text>

  <g transform="translate(36, 94)">
    <rect width="210" height="165" rx="12" fill="#F0EAF8" stroke="#8E7EB0" stroke-width="1.5"/>
    <text x="16" y="30" fill="#262033" font-family="Georgia, serif" font-size="16" font-weight="700">1. Cohort Fixtures</text>
    <text x="16" y="58" fill="#44375C" font-family="Helvetica, Arial, sans-serif" font-size="12">cohorts_v1.json</text>
    <text x="16" y="78" fill="#44375C" font-family="Helvetica, Arial, sans-serif" font-size="12">cohorts_v2.json</text>
    <text x="16" y="98" fill="#44375C" font-family="Helvetica, Arial, sans-serif" font-size="12">config/policy.json</text>
    <text x="16" y="128" fill="#5A4A78" font-family="Helvetica, Arial, sans-serif" font-size="11">4 quarterly cohorts x 12m</text>
    <text x="16" y="146" fill="#5A4A78" font-family="Helvetica, Arial, sans-serif" font-size="11">48 cohort-months / run</text>
  </g>

  <line x1="246" y1="176" x2="286" y2="176" stroke="#5A4A78" stroke-width="2.2"/>
  <polygon points="286,170 298,176 286,182" fill="#5A4A78"/>

  <g transform="translate(298, 94)">
    <rect width="235" height="165" rx="12" fill="#E6DDF4" stroke="#5A4A78" stroke-width="1.5"/>
    <text x="16" y="30" fill="#262033" font-family="Georgia, serif" font-size="16" font-weight="700">2. Unit Economics</text>
    <text x="16" y="58" fill="#44375C" font-family="Helvetica, Arial, sans-serif" font-size="12">Gross Margin % &amp; NRR %</text>
    <text x="16" y="78" fill="#44375C" font-family="Helvetica, Arial, sans-serif" font-size="12">CAC Payback Months</text>
    <text x="16" y="98" fill="#44375C" font-family="Helvetica, Arial, sans-serif" font-size="12">LTV:CAC Ratio &amp; Contrib</text>
    <text x="16" y="128" fill="#5A4A78" font-family="Helvetica, Arial, sans-serif" font-size="11">Blended vs. Cohort split</text>
    <text x="16" y="146" fill="#5A4A78" font-family="Helvetica, Arial, sans-serif" font-size="11">Resolution floor: 2.08%</text>
  </g>

  <line x1="533" y1="176" x2="573" y2="176" stroke="#5A4A78" stroke-width="2.2"/>
  <polygon points="573,170 585,176 573,182" fill="#5A4A78"/>

  <g transform="translate(585, 94)">
    <rect width="235" height="165" rx="12" fill="#DACCEB" stroke="#44375C" stroke-width="1.5"/>
    <text x="16" y="30" fill="#262033" font-family="Georgia, serif" font-size="16" font-weight="700">3. Cliff Gate</text>
    <text x="16" y="58" fill="#A83B54" font-family="Helvetica, Arial, sans-serif" font-size="12">GROSS_MARGIN_EROSION</text>
    <text x="16" y="78" fill="#A83B54" font-family="Helvetica, Arial, sans-serif" font-size="12">NRR_RETENTION_CLIFF</text>
    <text x="16" y="98" fill="#A83B54" font-family="Helvetica, Arial, sans-serif" font-size="12">LTV_CAC_FLOOR_BREACH</text>
    <text x="16" y="118" fill="#A83B54" font-family="Helvetica, Arial, sans-serif" font-size="12">CAC_PAYBACK_CLIFF</text>
    <text x="16" y="146" fill="#44375C" font-family="Helvetica, Arial, sans-serif" font-size="11">CI Gate: exit code 2</text>
  </g>

  <line x1="820" y1="176" x2="860" y2="176" stroke="#5A4A78" stroke-width="2.2"/>
  <polygon points="860,170 872,176 860,182" fill="#5A4A78"/>

  <g transform="translate(872, 94)">
    <rect width="212" height="165" rx="12" fill="#262033" stroke="#44375C" stroke-width="1.5"/>
    <text x="16" y="30" fill="#FAF8FD" font-family="Georgia, serif" font-size="16" font-weight="700">4. SQLite &amp; Explorer</text>
    <text x="16" y="58" fill="#DFD4F2" font-family="Helvetica, Arial, sans-serif" font-size="12">vw_cohort_unit_economics</text>
    <text x="16" y="78" fill="#DFD4F2" font-family="Helvetica, Arial, sans-serif" font-size="12">vw_blended_portfolio</text>
    <text x="16" y="98" fill="#DFD4F2" font-family="Helvetica, Arial, sans-serif" font-size="12">SQL Drift: $0.00</text>
    <text x="16" y="128" fill="#C4B6DF" font-family="Helvetica, Arial, sans-serif" font-size="11">docs/metrics.json</text>
    <text x="16" y="146" fill="#C4B6DF" font-family="Helvetica, Arial, sans-serif" font-size="11">Dusty Lavender Explorer</text>
  </g>
</svg>
"""
    (ROOT / "docs" / "architecture.svg").write_text(svg, encoding="utf-8")


def _render_charts() -> None:
    exp1 = json.loads(
        (ROOT / "experiments" / "results" / "exp01_blended_vs_cohort_cliffs.json").read_text(
            encoding="utf-8"
        )
    )
    exp2 = json.loads(
        (ROOT / "experiments" / "results" / "exp02_contribution_collapse_bridge.json").read_text(
            encoding="utf-8"
        )
    )

    # Chart 1: v1 vs v2 Net Contribution Profit by Cohort
    cids = [r["cohort_id"] for r in exp2["bridge"]]
    v1_c = [r["v1_net_contribution_usd"] / 1000.0 for r in exp2["bridge"]]
    v2_c = [r["v2_net_contribution_usd"] / 1000.0 for r in exp2["bridge"]]

    fig, ax = plt.subplots(figsize=(8.4, 4.6), dpi=180)
    fig.patch.set_facecolor(LILAC_BG)
    ax.set_facecolor(MIST)
    x = np.arange(len(cids))
    w = 0.35
    ax.bar(x - w / 2, v1_c, width=w, color=LAVENDER, edgecolor=PLUM_INK, linewidth=0.7, label="Baseline v1 Net Contrib ($k)")
    ax.bar(x + w / 2, v2_c, width=w, color=[ALERT_ROSE if v < 0 else PERIWINKLE for v in v2_c], edgecolor=PLUM_INK, linewidth=0.7, label="Candidate v2 Net Contrib ($k)")
    ax.axhline(0, color=PLUM_INK, linewidth=1.0)
    ax.set_xticks(x)
    ax.set_xticklabels(cids, color=PLUM_INK, fontsize=9.5)
    ax.set_ylabel("Year-1 Net Contribution ($ Thousands)", color=PLUM_INK, fontsize=10, fontweight="bold")
    ax.set_title("Cohort Net Contribution Collapse: v1 ($1.11M) vs. v2 ($69.9k)", color=PLUM_INK, fontsize=12, fontweight="bold", pad=12)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle=":", alpha=0.45, color=LAVENDER)
    ax.legend(frameon=True, facecolor=LILAC_BG, edgecolor=PERIWINKLE, fontsize=9)
    fig.tight_layout()
    fig.savefig(ROOT / "docs" / "charts" / "cohort_contribution_collapse.png")
    plt.close(fig)

    # Chart 2: Payback Months vs. 14.0m Ceiling
    labels = [r["cohort_id"] for r in exp1["cohorts"]] + ["BLENDED"]
    paybacks = [r["payback_months"] for r in exp1["cohorts"]] + [exp1["blended_payback_months"]]
    colors = [ALERT_ROSE if p > 14.0 else PERIWINKLE for p in paybacks[:-1]] + [PLUM_INK]

    fig, ax = plt.subplots(figsize=(8.4, 4.6), dpi=180)
    fig.patch.set_facecolor(LILAC_BG)
    ax.set_facecolor(MIST)
    bars = ax.bar(labels, paybacks, color=colors, width=0.52, edgecolor=PLUM_INK, linewidth=0.8)
    ax.axhline(14.0, color=ALERT_ROSE, linestyle="--", linewidth=1.2, label="14.0m Payback Ceiling")
    for bar, v in zip(bars, paybacks):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 0.35, f"{v:.2f}m", ha="center", va="bottom", color=PLUM_INK, fontsize=9, fontweight="bold")
    ax.set_ylim(0, 19.5)
    ax.set_ylabel("CAC Payback (Months)", color=PLUM_INK, fontsize=10, fontweight="bold")
    ax.set_title("Blended Payback (11.74m) Masks 2025-Q4 Enterprise Cliff (16.01m)", color=PLUM_INK, fontsize=12, fontweight="bold", pad=12)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle=":", alpha=0.45, color=LAVENDER)
    ax.legend(frameon=True, facecolor=LILAC_BG, edgecolor=PERIWINKLE, fontsize=9)
    fig.tight_layout()
    fig.savefig(ROOT / "docs" / "charts" / "cohort_payback_cliff.png")
    plt.close(fig)


def _render_social_preview(m: dict[str, object]) -> None:
    bg = Image.open(ROOT / "docs" / "bg-dusty-lavender.jpg").convert("RGBA").resize((1280, 640))
    overlay = Image.new("RGBA", (1280, 640), (38, 32, 51, 184))
    canvas = Image.alpha_composite(bg, overlay)
    draw = ImageDraw.Draw(canvas)

    def _font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
        for path in (
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ):
            if Path(path).exists():
                return ImageFont.truetype(path, size)
        return ImageFont.load_default()

    draw.rounded_rectangle((56, 56, 1224, 584), radius=24, outline=(223, 212, 242, 140), width=2)
    draw.text((96, 108), "COMMERCIAL FP&A UNIT ECONOMICS  |  FY2026", fill=(223, 212, 242, 255), font=_font(20))
    draw.text((96, 160), "customer-cohort-profitability-cliff", fill=(250, 248, 253, 255), font=_font(48))
    draw.text(
        (96, 236),
        "Cohort Gross Margin, NRR Cliff, CAC Payback, LTV:CAC Hurdle, and SQLite Parity",
        fill=(230, 223, 242, 255),
        font=_font(23),
    )

    kpis = [
        ("Contrib Drift", f"-${abs(m['contribution_drift_usd']):,.0f}"),
        ("CAC Inflation", f"+${m['cac_drift_usd']:,.0f}"),
        ("Q4 Payback Cliff", f"{m['q4_payback_months']:.2f}m"),
        ("Verification", f"{m['tests_passed']} Tests ({m['line_coverage_pct']:.2f}%)"),
    ]
    for idx, (lbl, val) in enumerate(kpis):
        x0 = 96 + idx * 278
        draw.rounded_rectangle((x0, 356, x0 + 258, 496), radius=16, fill=(250, 248, 253, 36), outline=(223, 212, 242, 115), width=1)
        draw.text((x0 + 20, 382), lbl, fill=(223, 212, 242, 255), font=_font(17))
        draw.text((x0 + 20, 424), val, fill=(250, 248, 253, 255), font=_font(25))

    canvas.convert("RGB").save(ROOT / "assets" / "social-preview.png", "PNG", optimize=True)


def main() -> int:
    m = json.loads((ROOT / "docs" / "metrics.json").read_text(encoding="utf-8"))
    _write_banner_svg(m)
    _write_architecture_svg()
    _render_charts()
    _render_social_preview(m)
    print("Rendered banner.svg, architecture.svg, 2 charts, and social-preview.png.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
