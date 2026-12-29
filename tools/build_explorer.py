"""Build dual-published Dusty Lavender interactive GitHub Pages explorer at / and docs/."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _build_css(bg_rel_path: str) -> str:
    return f"""/* Dusty Lavender Editorial Frosted-Glass Explorer */
:root {{
  --bg-ink: #262033;
  --accent: #5A4A78;
  --accent-soft: #8E7EB0;
  --glass-bg: rgba(250, 248, 253, 0.87);
  --glass-border: rgba(90, 74, 120, 0.24);
  --muted: #5A4A78;
  --alert: #A83B54;
}}
body.dark {{
  --bg-ink: #FAF8FD;
  --accent: #C9BBE6;
  --accent-soft: #9E8DC2;
  --glass-bg: rgba(30, 25, 42, 0.85);
  --glass-border: rgba(223, 212, 242, 0.22);
  --muted: #D4C8EB;
  --alert: #F08DA3;
}}
* {{ box-sizing: border-box; }}
body {{
  margin: 0;
  font-family: "Plus Jakarta Sans", -apple-system, BlinkMacSystemFont, sans-serif;
  color: var(--bg-ink);
  background: url("{bg_rel_path}") center / cover fixed no-repeat;
  min-height: 100vh;
  line-height: 1.55;
}}
.shell {{
  max-width: 1120px;
  margin: 0 auto;
  padding: 28px 20px 64px;
}}
.glass {{
  background: var(--glass-bg);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border: 1px solid var(--glass-border);
  border-radius: 20px;
  padding: 26px 28px;
  margin-bottom: 22px;
  box-shadow: 0 14px 36px rgba(38, 32, 51, 0.14);
}}
.topbar {{
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}}
h1, h2, h3 {{
  font-family: "Cormorant Garamond", Georgia, serif;
  margin: 0 0 8px;
  letter-spacing: -0.01em;
}}
h1 {{ font-size: 2.4rem; line-height: 1.1; }}
h2 {{ font-size: 1.65rem; }}
.eyebrow {{
  font-size: 0.78rem;
  text-transform: uppercase;
  letter-spacing: 0.14em;
  color: var(--muted);
  font-weight: 600;
}}
.toggle-btn {{
  background: var(--accent);
  color: #FAF8FD;
  border: none;
  border-radius: 999px;
  padding: 9px 18px;
  font-weight: 600;
  cursor: pointer;
}}
body.dark .toggle-btn {{ color: #262033; }}
.kpi-grid {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
  gap: 14px;
  margin-top: 18px;
}}
.kpi {{
  border: 1px solid var(--glass-border);
  border-radius: 14px;
  padding: 16px;
  background: rgba(255, 255, 255, 0.30);
}}
body.dark .kpi {{ background: rgba(255, 255, 255, 0.05); }}
.kpi-label {{ font-size: 0.8rem; color: var(--muted); }}
.kpi-val {{ font-size: 1.55rem; font-weight: 700; margin-top: 4px; }}
.grid-2 {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(340px, 1fr));
  gap: 18px;
}}
img.chart {{
  width: 100%;
  border-radius: 14px;
  border: 1px solid var(--glass-border);
}}
table {{
  width: 100%;
  border-collapse: collapse;
  font-size: 0.92rem;
}}
th, td {{
  padding: 10px 12px;
  border-bottom: 1px solid var(--glass-border);
  text-align: left;
}}
th {{ color: var(--muted); font-weight: 600; }}
"""


def _build_html(m: dict[str, object], exp1: dict[str, object], asset_prefix: str) -> str:
    rows_html = []
    for r in exp1["cohorts"]:
        rows_html.append(
            "<tr>"
            f"<td><code>{r['cohort_id']}</code></td>"
            f"<td>{r['segment']}</td>"
            f"<td>{r['gross_margin_pct']:.2f}%</td>"
            f"<td>{r['nrr_pct']:.2f}%</td>"
            f"<td>{r['payback_months']:.2f}m</td>"
            f"<td>{r['ltv_cac_ratio']:.2f}x</td>"
            f"<td>${r['net_contribution_usd']:,.2f}</td>"
            "</tr>"
        )
    table_body = "\n".join(rows_html)
    chart1 = f"{asset_prefix}charts/cohort_contribution_collapse.png"
    chart2 = f"{asset_prefix}charts/cohort_payback_cliff.png"
    demo_gif = f"{asset_prefix}demo/demo.gif"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>customer-cohort-profitability-cliff | Dusty Lavender Explorer</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Plus+Jakarta+Sans:wght@400;600;700&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="styles.css" />
</head>
<body>
  <main class="shell">
    <section class="glass">
      <div class="topbar">
        <div>
          <div class="eyebrow">FY{m['fiscal_year']} Commercial FP&amp;A Unit Economics</div>
          <h1>customer-cohort-profitability-cliff</h1>
        </div>
        <button class="toggle-btn" id="themeToggle" type="button">Toggle Light / Dark</button>
      </div>
      <p>Deterministic quarterly cohort Gross Margin %, NRR cliff, CAC payback, LTV:CAC hurdle, and SQLite contribution parity across {m['row_count']} cohort-months.</p>
      <div class="kpi-grid">
        <div class="kpi"><div class="kpi-label">Net Contribution Drift</div><div class="kpi-val">-${abs(m['contribution_drift_usd']):,.2f}</div></div>
        <div class="kpi"><div class="kpi-label">CAC Spend Inflation</div><div class="kpi-val">+${m['cac_drift_usd']:,.2f}</div></div>
        <div class="kpi"><div class="kpi-label">Blended LTV:CAC (v2)</div><div class="kpi-val">{m['v2_blended_ltv_cac_ratio']:.2f}x</div></div>
        <div class="kpi"><div class="kpi-label">SQLite Parity Drift</div><div class="kpi-val">${m['sql_parity_drift_usd']:.2f}</div></div>
      </div>
    </section>

    <section class="glass">
      <h2>Candidate v2 Cohort Scorecard ({m['fault_count']} Orthogonal Cliffs)</h2>
      <table>
        <thead>
          <tr><th>Cohort</th><th>Segment</th><th>GM %</th><th>NRR %</th><th>Payback</th><th>LTV:CAC</th><th>Net Contrib</th></tr>
        </thead>
        <tbody>
          {table_body}
        </tbody>
      </table>
    </section>

    <section class="glass">
      <h2>Contribution Collapse &amp; Payback Cliff Diagnostics</h2>
      <div class="grid-2">
        <img class="chart" src="{chart1}" alt="Cohort net contribution collapse chart" />
        <img class="chart" src="{chart2}" alt="Cohort CAC payback cliff chart" />
      </div>
    </section>

    <section class="glass">
      <h2>Recorded CLI Governance Demo</h2>
      <img class="chart" src="{demo_gif}" alt="CLI verification demo" />
    </section>
  </main>
  <script>
    const btn = document.getElementById("themeToggle");
    btn.addEventListener("click", () => document.body.classList.toggle("dark"));
  </script>
</body>
</html>
"""


def main() -> int:
    m = json.loads((ROOT / "docs" / "metrics.json").read_text(encoding="utf-8"))
    exp1 = json.loads(
        (ROOT / "experiments" / "results" / "exp01_blended_vs_cohort_cliffs.json").read_text(
            encoding="utf-8"
        )
    )

    (ROOT / "styles.css").write_text(_build_css("docs/bg-dusty-lavender.jpg"), encoding="utf-8")
    (ROOT / "index.html").write_text(_build_html(m, exp1, "docs/"), encoding="utf-8")

    (ROOT / "docs" / "styles.css").write_text(_build_css("bg-dusty-lavender.jpg"), encoding="utf-8")
    (ROOT / "docs" / "index.html").write_text(_build_html(m, exp1, ""), encoding="utf-8")

    print("Built dual-published Dusty Lavender explorer at / and docs/.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
