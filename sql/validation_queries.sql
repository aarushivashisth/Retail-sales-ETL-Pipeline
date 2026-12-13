-- Select retail_sales_db in the client first. The loader runs these same checks.
SELECT (SELECT COUNT(*) FROM dim_customer) AS dim_customer,
       (SELECT COUNT(*) FROM dim_country) AS dim_country,
       (SELECT COUNT(*) FROM dim_product) AS dim_product,
       (SELECT COUNT(*) FROM dim_date) AS dim_date,
       (SELECT COUNT(*) FROM data_quality_issue) AS data_quality_issue,
       (SELECT COUNT(*) FROM dim_customer WHERE is_placeholder AND customer_id=-1) AS placeholders;

SELECT COUNT(*) AS fact_invoice_line, COUNT(DISTINCT source_id) AS distinct_sources,
       COUNT(*) - COUNT(DISTINCT source_id) AS duplicate_sources,
       SUM(unit_gbp < 0) AS negative_prices,
       SUM(fx_rate_date > DATE(invoice_timestamp)) AS future_fx,
       SUM(gross_gbp <> quantity * unit_gbp OR gross_usd <> gross_gbp * fx_rate) AS invalid_amounts,
       SUM(is_cancellation) AS cancellations, SUM(is_stock_writeoff) AS writeoffs,
       SUM(is_non_product) AS non_products, SUM(unit_gbp=0) AS zero_prices,
       SUM(quantity) AS signed_units, SUM(excel_row) AS row_sum,
       BIT_XOR(CRC32(source_id)) AS source_xor
FROM fact_invoice_line;

SELECT COUNT(DISTINCT CASE WHEN NOT c.is_placeholder THEN c.customer_id END) AS known_customers,
       SUM(c.customer_key IS NULL OR p.product_key IS NULL OR g.country_key IS NULL
           OR d.date_key IS NULL) AS orphans,
       SUM(c.is_placeholder <> f.is_placeholder_customer OR p.is_non_product <> f.is_non_product
           OR d.calendar_date <> DATE(f.invoice_timestamp)) AS inconsistent_dimensions
FROM fact_invoice_line f
LEFT JOIN dim_customer c USING (customer_key)
LEFT JOIN dim_product p USING (product_key)
LEFT JOIN dim_country g USING (country_key)
LEFT JOIN dim_date d USING (date_key);

SELECT COUNT(DISTINCT source_id) AS affected_sources,
       BIT_XOR(CRC32(CONCAT_WS('|',source_id,rule_number,issue_type))) AS event_xor
FROM data_quality_issue;

SELECT rule_number, COUNT(*) AS events FROM data_quality_issue
GROUP BY rule_number ORDER BY rule_number;

-- Keep exact sums for automated comparison and round only for display.
WITH totals AS (
 SELECT 'Net sales' AS measure, SUM(gross_gbp) AS gbp, SUM(gross_usd) AS usd
 FROM fact_invoice_line WHERE sales_eligible
 UNION ALL
 SELECT 'Product-only net sales', SUM(gross_gbp), SUM(gross_usd)
 FROM fact_invoice_line WHERE product_eligible
 UNION ALL
 SELECT 'December 2010 net sales', SUM(gross_gbp), SUM(gross_usd)
 FROM fact_invoice_line WHERE sales_eligible AND date_key BETWEEN 20101201 AND 20101231
)
SELECT measure, gbp, usd, ROUND(gbp,2) AS display_gbp, ROUND(usd,2) AS display_usd
FROM totals;

SELECT p.stock_code, SUM(f.gross_usd) AS exact_usd, ROUND(SUM(f.gross_usd),2) AS display_usd
FROM fact_invoice_line f JOIN dim_product p USING (product_key)
WHERE f.product_eligible AND f.date_key BETWEEN 20110301 AND 20110331
GROUP BY p.stock_code ORDER BY exact_usd DESC, p.stock_code LIMIT 5;
