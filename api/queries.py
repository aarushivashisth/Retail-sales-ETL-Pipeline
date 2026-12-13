"""Read-only statements. Date keys are integers in YYYYMMDD order."""
from sqlalchemy import text

CUSTOMER = text("""
    WITH history AS (
        SELECT c.customer_id, f.*
        FROM dim_customer c JOIN fact_invoice_line f USING (customer_key)
        WHERE c.customer_id = :customer_id AND NOT c.is_placeholder
    ), latest AS (
        SELECT customer_id, country_key FROM history
        ORDER BY invoice_timestamp DESC, source_sheet DESC, excel_row DESC LIMIT 1
    ), totals AS (
        SELECT DATE(MIN(invoice_timestamp)) AS first_order_date,
               DATE(MAX(invoice_timestamp)) AS last_order_date,
               COUNT(DISTINCT invoice_number) AS invoice_count,
               ROUND(COALESCE(SUM(gross_gbp), 0), 2) AS total_spend_gbp,
               ROUND(COALESCE(SUM(gross_usd), 0), 2) AS total_spend_usd
        FROM history WHERE sales_eligible
    )
    SELECT l.customer_id, g.country_name AS country, g.region, t.*
    FROM latest l JOIN dim_country g USING (country_key) CROSS JOIN totals t
""")

PRODUCTS = text("""
    SELECT p.stock_code, p.canonical_description AS description,
           ROUND(SUM(f.gross_usd), 2) AS revenue_usd
    FROM fact_invoice_line f JOIN dim_product p USING (product_key)
    WHERE f.product_eligible AND f.date_key >= :lo AND f.date_key < :hi
    GROUP BY p.stock_code, p.canonical_description
    ORDER BY SUM(f.gross_usd) DESC, p.stock_code ASC LIMIT :limit
""")

MONTHLY = text("""
    SELECT d.year_month_label AS month, COUNT(DISTINCT f.invoice_number) AS invoice_count,
           SUM(CASE WHEN f.product_eligible THEN f.quantity ELSE 0 END) AS units_sold,
           ROUND(SUM(f.gross_gbp), 2) AS revenue_gbp,
           ROUND(SUM(f.gross_usd), 2) AS revenue_usd
    FROM fact_invoice_line f JOIN dim_date d USING (date_key)
    JOIN dim_country g USING (country_key)
    WHERE f.sales_eligible AND f.date_key >= :lo AND f.date_key < :hi
      AND (:region IS NULL OR g.region = :region)
    GROUP BY d.year_month_label ORDER BY d.year_month_label
""")

RULES = text("""
    SELECT rule_number, COUNT(*) FROM data_quality_issue GROUP BY rule_number
""")
QUALITY = text("""
    SELECT COUNT(*) AS total_events, COUNT(DISTINCT source_id) AS affected_source_rows
    FROM data_quality_issue
""")
