-- ============================================================================
-- Coffee Shop Sales & Menu Performance — Verified SQL Analysis Queries
-- Compatible with SQLite / PostgreSQL star schema:
--   fact_transactions, dim_date, dim_stores, dim_products
-- ============================================================================

-- 1. Executive KPIs (line-item grain)
SELECT
    COUNT(*) AS total_transactions,
    SUM(transaction_qty) AS total_units_sold,
    ROUND(SUM(revenue), 2) AS total_revenue,
    ROUND(AVG(revenue), 2) AS avg_line_value
FROM fact_transactions;

-- 2. Monthly Revenue & Calendar-Normalized Daily Run-Rate (with LAG window)
WITH monthly_stats AS (
    SELECT
        d.year_month,
        d.month_name,
        COUNT(DISTINCT f.date_key) AS active_days,
        ROUND(SUM(f.revenue), 2) AS total_revenue,
        SUM(f.transaction_qty) AS units_sold,
        COUNT(*) AS transactions,
        ROUND(SUM(f.revenue) / COUNT(DISTINCT f.date_key), 2) AS daily_run_rate
    FROM fact_transactions f
    JOIN dim_date d ON f.date_key = d.date_key
    GROUP BY d.year_month, d.month_name
)
SELECT
    year_month,
    month_name,
    active_days,
    total_revenue,
    daily_run_rate,
    units_sold,
    transactions,
    ROUND(
        (total_revenue - LAG(total_revenue) OVER (ORDER BY year_month))
        * 100.0 / NULLIF(LAG(total_revenue) OVER (ORDER BY year_month), 0),
        2
    ) AS mom_revenue_pct,
    ROUND(
        (daily_run_rate - LAG(daily_run_rate) OVER (ORDER BY year_month))
        * 100.0 / NULLIF(LAG(daily_run_rate) OVER (ORDER BY year_month), 0),
        2
    ) AS mom_daily_pct
FROM monthly_stats
ORDER BY year_month;

-- 3. Store Performance & Avg Line Value Comparison
SELECT
    s.store_location,
    ROUND(SUM(f.revenue), 2) AS total_revenue,
    ROUND(SUM(f.revenue) * 100.0 / SUM(SUM(f.revenue)) OVER (), 2) AS revenue_share_pct,
    COUNT(*) AS transactions,
    SUM(f.transaction_qty) AS units_sold,
    ROUND(AVG(f.revenue), 2) AS avg_line_value
FROM fact_transactions f
JOIN dim_stores s ON f.store_id = s.store_id
GROUP BY s.store_location
ORDER BY total_revenue DESC;

-- 4. Daypart Intensity Normalized by Active Hours & 181 Operating Days
SELECT
    f.daypart,
    COUNT(DISTINCT f.transaction_hour) AS active_hours,
    ROUND(SUM(f.revenue), 2) AS total_revenue,
    ROUND(SUM(f.revenue) / COUNT(DISTINCT f.transaction_hour), 2) AS six_mo_rev_per_clock_hr,
    ROUND(SUM(f.revenue) / (COUNT(DISTINCT f.transaction_hour) * COUNT(DISTINCT f.date_key)), 2) AS avg_daily_rev_per_hr,
    ROUND(SUM(f.revenue) * 100.0 / SUM(SUM(f.revenue)) OVER (), 2) AS revenue_share_pct,
    COUNT(*) AS transactions,
    SUM(f.transaction_qty) AS units_sold
FROM fact_transactions f
GROUP BY f.daypart
ORDER BY total_revenue DESC;

-- 5. Category Mix (Weighted Avg Unit Price = Revenue / Units Sold) & Top 3 SKUs per Category
SELECT
    p.product_category,
    ROUND(SUM(f.revenue), 2) AS total_revenue,
    ROUND(SUM(f.revenue) * 100.0 / SUM(SUM(f.revenue)) OVER (), 2) AS revenue_share_pct,
    SUM(f.transaction_qty) AS units_sold,
    COUNT(*) AS transactions,
    ROUND(SUM(f.revenue) * 1.0 / SUM(f.transaction_qty), 2) AS weighted_avg_unit_price
FROM fact_transactions f
JOIN dim_products p ON f.product_id = p.product_id
GROUP BY p.product_category
ORDER BY total_revenue DESC;

WITH sku_totals AS (
    SELECT
        p.product_category,
        p.product_detail,
        SUM(f.transaction_qty) AS units_sold,
        ROUND(SUM(f.revenue), 2) AS total_revenue,
        DENSE_RANK() OVER (PARTITION BY p.product_category ORDER BY SUM(f.revenue) DESC) AS category_rank
    FROM fact_transactions f
    JOIN dim_products p ON f.product_id = p.product_id
    GROUP BY p.product_category, p.product_detail
)
SELECT product_category, category_rank, product_detail, units_sold, total_revenue
FROM sku_totals
WHERE category_rank <= 3
ORDER BY product_category, category_rank;

-- 7. Store Avg Line Value Decomposition (Units/Line x Revenue/Unit)
SELECT
    s.store_location,
    ROUND(SUM(f.revenue), 2) AS total_revenue,
    COUNT(*) AS transactions,
    SUM(f.transaction_qty) AS units_sold,
    ROUND(SUM(f.revenue) / COUNT(*), 2) AS avg_line_value,
    ROUND(SUM(f.transaction_qty) * 1.0 / COUNT(*), 2) AS units_per_line,
    ROUND(SUM(f.revenue) / SUM(f.transaction_qty), 2) AS avg_revenue_per_unit
FROM fact_transactions f
JOIN dim_stores s ON f.store_id = s.store_id
GROUP BY s.store_location
ORDER BY avg_line_value DESC;

-- 8. Weekday vs. Weekend Daily Revenue by Store (130 Weekdays vs. 51 Weekend Days)
SELECT
    s.store_location,
    CASE WHEN d.is_weekend THEN 'Weekend' ELSE 'Weekday' END AS day_type,
    COUNT(DISTINCT f.date_key) AS operating_days,
    ROUND(SUM(f.revenue), 2) AS total_revenue,
    ROUND(SUM(f.revenue) / COUNT(DISTINCT f.date_key), 2) AS daily_revenue,
    ROUND(COUNT(*) * 1.0 / COUNT(DISTINCT f.date_key), 1) AS daily_transactions,
    ROUND(SUM(f.revenue) / COUNT(*), 2) AS avg_line_value
FROM fact_transactions f
JOIN dim_stores s ON f.store_id = s.store_id
JOIN dim_date d ON f.date_key = d.date_key
GROUP BY s.store_location, day_type
ORDER BY s.store_location, day_type;
