CREATE TABLE IF NOT EXISTS cohort_months (
    run_id TEXT NOT NULL,
    cohort_id TEXT NOT NULL,
    segment TEXT NOT NULL,
    tenure_month INTEGER NOT NULL,
    revenue_usd REAL NOT NULL,
    cogs_usd REAL NOT NULL,
    gross_profit_usd REAL NOT NULL,
    cac_usd REAL NOT NULL,
    PRIMARY KEY (run_id, cohort_id, tenure_month)
);

CREATE TABLE IF NOT EXISTS cohort_faults (
    fault_id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL,
    severity TEXT NOT NULL,
    cohort_id TEXT NOT NULL,
    metric_value REAL NOT NULL,
    threshold_value REAL NOT NULL,
    detail TEXT NOT NULL
);

CREATE VIEW IF NOT EXISTS vw_cohort_unit_economics AS
SELECT
    run_id,
    cohort_id,
    segment,
    COUNT(*) AS tenure_months,
    ROUND(SUM(revenue_usd), 2) AS total_revenue_usd,
    ROUND(SUM(cogs_usd), 2) AS total_cogs_usd,
    ROUND(SUM(gross_profit_usd), 2) AS total_gross_profit_usd,
    ROUND(SUM(cac_usd), 2) AS total_cac_usd,
    ROUND(SUM(gross_profit_usd) - SUM(cac_usd), 2) AS net_contribution_usd,
    ROUND(100.0 * SUM(gross_profit_usd) / SUM(revenue_usd), 2) AS gross_margin_pct
FROM cohort_months
GROUP BY run_id, cohort_id, segment
ORDER BY run_id, cohort_id;

CREATE VIEW IF NOT EXISTS vw_blended_portfolio AS
SELECT
    run_id,
    COUNT(*) AS cohort_month_rows,
    ROUND(SUM(revenue_usd), 2) AS total_revenue_usd,
    ROUND(SUM(gross_profit_usd), 2) AS total_gross_profit_usd,
    ROUND(SUM(cac_usd), 2) AS total_cac_usd,
    ROUND(SUM(gross_profit_usd) - SUM(cac_usd), 2) AS net_contribution_usd,
    ROUND(100.0 * SUM(gross_profit_usd) / SUM(revenue_usd), 2) AS blended_gm_pct
FROM cohort_months
GROUP BY run_id
ORDER BY run_id;
