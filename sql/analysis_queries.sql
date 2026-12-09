-- =============================================================================
-- TokoKita E-Commerce Analysis: SQL layer (SQLite)
-- Each query starts with "-- name: <query_name>" so src/run_sql.py can run it
-- and save the result to outputs/sql_results/<query_name>.csv
-- Business definitions:
--   * "Valid" order  = status IN ('Completed', 'Returned') -> excludes Cancelled
--   * Net revenue    = quantity * unit_price - discount (excludes Returned orders)
--   * AOV            = net revenue / number of completed orders
-- =============================================================================


-- name: 01_kpi_by_year
-- Headline KPIs per year
WITH order_totals AS (
    SELECT o.order_id,
           o.customer_id,
           CAST(strftime('%Y', o.order_date) AS INTEGER) AS yr,
           o.status,
           SUM(oi.net_revenue)  AS net_revenue,
           SUM(oi.gross_profit) AS gross_profit,
           SUM(oi.discount_amount) AS discount
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    GROUP BY o.order_id
)
SELECT yr,
       COUNT(*)                                                        AS total_orders,
       SUM(status = 'Completed')                                       AS completed_orders,
       ROUND(100.0 * SUM(status = 'Cancelled') / COUNT(*), 2)          AS cancel_rate_pct,
       ROUND(100.0 * SUM(status = 'Returned')  / COUNT(*), 2)          AS return_rate_pct,
       COUNT(DISTINCT CASE WHEN status = 'Completed' THEN customer_id END) AS active_customers,
       ROUND(SUM(CASE WHEN status = 'Completed' THEN net_revenue END) / 1e9, 3)  AS net_revenue_bn_idr,
       ROUND(SUM(CASE WHEN status = 'Completed' THEN gross_profit END) / 1e9, 3) AS gross_profit_bn_idr,
       ROUND(100.0 * SUM(CASE WHEN status = 'Completed' THEN gross_profit END)
                   / SUM(CASE WHEN status = 'Completed' THEN net_revenue END), 2) AS gross_margin_pct,
       ROUND(SUM(CASE WHEN status = 'Completed' THEN net_revenue END)
             / SUM(status = 'Completed'), 0)                           AS aov_idr,
       ROUND(100.0 * SUM(CASE WHEN status = 'Completed' THEN discount END)
                   / SUM(CASE WHEN status = 'Completed' THEN net_revenue + discount END), 2) AS discount_rate_pct
FROM order_totals
GROUP BY yr
ORDER BY yr;


-- name: 02_monthly_revenue_growth
-- Monthly revenue with month-over-month and year-over-year growth (window functions)
WITH monthly AS (
    SELECT strftime('%Y-%m', o.order_date) AS month,
           COUNT(DISTINCT o.order_id)       AS orders,
           SUM(oi.net_revenue)              AS net_revenue
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.status = 'Completed'
    GROUP BY month
)
SELECT month,
       orders,
       net_revenue,
       ROUND(100.0 * (net_revenue - LAG(net_revenue, 1)  OVER w) / LAG(net_revenue, 1)  OVER w, 1) AS mom_growth_pct,
       ROUND(100.0 * (net_revenue - LAG(net_revenue, 12) OVER w) / LAG(net_revenue, 12) OVER w, 1) AS yoy_growth_pct,
       ROUND(AVG(net_revenue) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 0)   AS rolling_3m_avg
FROM monthly
WINDOW w AS (ORDER BY month)
ORDER BY month;


-- name: 03_category_performance
-- Revenue, margin and discount dependence by category, 2023 vs 2024
SELECT p.category,
       ROUND(SUM(CASE WHEN strftime('%Y', o.order_date) = '2023' THEN oi.net_revenue END) / 1e6, 1) AS rev_2023_mn,
       ROUND(SUM(CASE WHEN strftime('%Y', o.order_date) = '2024' THEN oi.net_revenue END) / 1e6, 1) AS rev_2024_mn,
       ROUND(100.0 * (1.0 * SUM(CASE WHEN strftime('%Y', o.order_date) = '2024' THEN oi.net_revenue END)
                    / SUM(CASE WHEN strftime('%Y', o.order_date) = '2023' THEN oi.net_revenue END) - 1), 1) AS yoy_growth_pct,
       ROUND(100.0 * SUM(oi.net_revenue) / SUM(SUM(oi.net_revenue)) OVER (), 1) AS revenue_share_pct,
       ROUND(100.0 * SUM(oi.gross_profit) / SUM(oi.net_revenue), 1)           AS gross_margin_pct,
       ROUND(100.0 * SUM(oi.gross_profit) / SUM(SUM(oi.gross_profit)) OVER (), 1) AS profit_share_pct
FROM order_items oi
JOIN orders   o ON o.order_id   = oi.order_id
JOIN products p ON p.product_id = oi.product_id
WHERE o.status = 'Completed'
GROUP BY p.category
ORDER BY SUM(oi.net_revenue) DESC;


-- name: 04_top_products_per_category
-- Top 3 products per category by revenue (ranking with DENSE_RANK)
WITH product_rev AS (
    SELECT p.category, p.product_name, p.product_id,
           SUM(oi.quantity)    AS units_sold,
           SUM(oi.net_revenue) AS net_revenue
    FROM order_items oi
    JOIN orders   o ON o.order_id   = oi.order_id
    JOIN products p ON p.product_id = oi.product_id
    WHERE o.status = 'Completed'
    GROUP BY p.product_id
), ranked AS (
    SELECT *, DENSE_RANK() OVER (PARTITION BY category ORDER BY net_revenue DESC) AS rnk
    FROM product_rev
)
SELECT category, rnk, product_name, units_sold, net_revenue
FROM ranked
WHERE rnk <= 3
ORDER BY category, rnk;


-- name: 05_monthly_cohort_retention
-- Customer cohort retention: % of each first-purchase cohort that buys again in month N
WITH valid AS (
    SELECT customer_id, order_date
    FROM orders
    WHERE status IN ('Completed', 'Returned')
), first_order AS (
    SELECT customer_id, MIN(order_date) AS first_date
    FROM valid
    GROUP BY customer_id
), activity AS (
    SELECT DISTINCT
           strftime('%Y-%m', f.first_date) AS cohort,
           v.customer_id,
           (CAST(strftime('%Y', v.order_date) AS INTEGER) - CAST(strftime('%Y', f.first_date) AS INTEGER)) * 12
         + (CAST(strftime('%m', v.order_date) AS INTEGER) - CAST(strftime('%m', f.first_date) AS INTEGER)) AS month_number
    FROM valid v
    JOIN first_order f ON f.customer_id = v.customer_id
), cohort_size AS (
    SELECT cohort, COUNT(*) AS customers FROM activity WHERE month_number = 0 GROUP BY cohort
)
SELECT a.cohort,
       s.customers AS cohort_size,
       a.month_number,
       COUNT(*)    AS active_customers,
       ROUND(100.0 * COUNT(*) / s.customers, 1) AS retention_pct
FROM activity a
JOIN cohort_size s ON s.cohort = a.cohort
GROUP BY a.cohort, a.month_number
ORDER BY a.cohort, a.month_number;


-- name: 06_channel_quality
-- Acquisition channel quality: customers acquired, repeat rate, 180-day value
WITH valid AS (
    SELECT o.order_id, o.customer_id, o.order_date, SUM(oi.net_revenue) AS rev
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.status = 'Completed'
    GROUP BY o.order_id
), first_order AS (
    SELECT customer_id, MIN(order_date) AS first_date FROM valid GROUP BY customer_id
), cust AS (
    SELECT f.customer_id,
           c.acquisition_channel,
           f.first_date,
           COUNT(v.order_id) AS orders_180d,
           SUM(v.rev)        AS rev_180d
    FROM first_order f
    JOIN customers c ON c.customer_id = f.customer_id
    JOIN valid v     ON v.customer_id = f.customer_id
                    AND julianday(v.order_date) - julianday(f.first_date) <= 180
    WHERE f.first_date < '2024-07-01'          -- every customer has a full 180-day window
    GROUP BY f.customer_id
)
SELECT acquisition_channel,
       COUNT(*)                                          AS customers,
       ROUND(100.0 * AVG(orders_180d > 1), 1)            AS repeat_rate_180d_pct,
       ROUND(AVG(orders_180d), 2)                        AS avg_orders_180d,
       ROUND(AVG(rev_180d), 0)                           AS avg_value_180d_idr
FROM cust
GROUP BY acquisition_channel
ORDER BY avg_value_180d_idr DESC;


-- name: 07_channel_mix_by_year
-- How the mix of newly acquired customers shifted between years
WITH first_order AS (
    SELECT customer_id, MIN(order_date) AS first_date
    FROM orders WHERE status IN ('Completed', 'Returned')
    GROUP BY customer_id
)
SELECT strftime('%Y', f.first_date) AS yr,
       c.acquisition_channel,
       COUNT(*) AS new_customers,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY strftime('%Y', f.first_date)), 1) AS share_pct
FROM first_order f
JOIN customers c ON c.customer_id = f.customer_id
GROUP BY yr, c.acquisition_channel
ORDER BY yr, new_customers DESC;


-- name: 08_region_performance
-- Regional revenue, delivery speed, rating and repeat rate
WITH cust_orders AS (
    SELECT customer_id, COUNT(*) AS n_orders
    FROM orders WHERE status = 'Completed'
    GROUP BY customer_id
)
SELECT c.region,
       COUNT(DISTINCT o.customer_id)                                   AS customers,
       ROUND(SUM(oi.net_revenue) / 1e6, 1)                             AS net_revenue_mn,
       ROUND(AVG(o.delivery_days), 2)                                  AS avg_delivery_days,
       ROUND(AVG(o.review_score), 2)                                   AS avg_review_score,
       ROUND(100.0 * (SELECT AVG(co.n_orders > 1)
                      FROM cust_orders co
                      JOIN customers c2 ON c2.customer_id = co.customer_id
                      WHERE c2.region = c.region), 1)                  AS repeat_customer_pct
FROM orders o
JOIN customers   c  ON c.customer_id = o.customer_id
JOIN order_items oi ON oi.order_id   = o.order_id
WHERE o.status = 'Completed'
GROUP BY c.region
ORDER BY net_revenue_mn DESC;


-- name: 09_delivery_vs_rating
-- Does delivery speed drive customer satisfaction?
SELECT CASE WHEN delivery_days <= 2 THEN '1-2 days'
            WHEN delivery_days <= 4 THEN '3-4 days'
            WHEN delivery_days <= 6 THEN '5-6 days'
            ELSE '7+ days' END                       AS delivery_bucket,
       COUNT(*)                                      AS reviewed_orders,
       ROUND(AVG(review_score), 2)                   AS avg_score,
       ROUND(100.0 * AVG(review_score <= 3), 1)      AS pct_low_reviews_1to3
FROM orders
WHERE status = 'Completed' AND review_score IS NOT NULL
GROUP BY delivery_bucket
ORDER BY MIN(delivery_days);


-- name: 10_payment_method_risk
-- Cancellation rate by payment method
SELECT payment_method,
       COUNT(*)                                          AS orders,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS share_pct,
       ROUND(100.0 * AVG(status = 'Cancelled'), 1)        AS cancel_rate_pct
FROM orders
WHERE payment_method <> 'Unknown'
GROUP BY payment_method
ORDER BY cancel_rate_pct DESC;


-- name: 11_campaign_days
-- Contribution of mega-sale "double dates" (9.9, 10.10, 11.11, 12.12)
WITH daily AS (
    SELECT date(o.order_date) AS d,
           CAST(strftime('%m', o.order_date) AS INTEGER) AS m,
           CAST(strftime('%d', o.order_date) AS INTEGER) AS dd,
           SUM(oi.net_revenue) AS rev
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.status = 'Completed'
    GROUP BY d
)
SELECT CASE WHEN m = dd AND m >= 9 THEN 'Double-date sale day' ELSE 'Regular day' END AS day_type,
       COUNT(*)                     AS days,
       ROUND(AVG(rev), 0)           AS avg_daily_revenue,
       ROUND(100.0 * SUM(rev) / (SELECT SUM(rev) FROM daily), 2) AS revenue_share_pct
FROM daily
GROUP BY day_type;
