# Data Dictionary

## Reading the snapshot

A fact is one retained source line. An event is one issue on a source line, including rejected lines. A run is one logged attempt. Match a report to `etl_run_log.run_id` before comparing totals. Facts and events contain only the current snapshot. The log stores historical comparisons.

API month inputs accept 0001-01 through 9999-12. The integer `date_key` lower bound is inclusive and the next month is exclusive. Customer inputs follow the signed INT storage range and [placeholder rules](../ASSUMPTIONS.md).

## Phase 4 API

| GET route | JSON contract |
|---|---|
| /health | status and database strings after a successful probe |
| /customers/{customer_id}/summary | Integer business customer_id, latest country and region, nullable ISO first_order_date and last_order_date, invoice_count, total_spend_gbp and total_spend_usd |
| /products/top | Array of exact stock_code, canonical description and revenue_usd |
| /kpis/monthly | Array of month (YYYY-MM), invoice_count, signed integer units_sold, revenue_gbp and revenue_usd |
| /data-quality/summary | by_rule maps R1 through R8 to event counts. total_events counts logs and affected_source_rows counts distinct source_id values |

Money fields are decimal strings with two places. Invoice counts are distinct eligible identifiers including cancellations. Units include only product-eligible lines. See [metric decisions](../ASSUMPTIONS.md) for population and geography.

## Phase 2 derived fields

One row represents one retained invoice line. The eight workbook fields remain available alongside these fields.

| Fields | Meaning |
|---|---|
| source_sheet, excel_row, source_id | Worksheet, original integer row including the header offset, and unique sheet:row text |
| is_cancellation, is_stock_writeoff | Separate, mutually exclusive R2 booleans |
| customer_id, is_placeholder_customer | Integer ID and flag for the reserved cash ID -1 |
| is_non_product, non_product_reason | R4 flag and optional CSV reason |
| unit_gbp, is_free_sample | Decimal price and zero-price flag |
| gross_gbp, gross_usd | Signed unrounded Decimal values |
| fx_rate, fx_rate_date | Decimal USD per GBP and actual market day stored at midnight |
| country_name, region | Reference strings, including Unknown |
| sales_eligible, product_eligible | Include in net sales, or in the narrower product total |

The local issues CSV uses the three source fields, Invoice and StockCode to locate a line. Each event carries rule, issue type, kind (classification, correction or rejection), reason, action, original and corrected. The last field can hold the retained ID, lookup reason or rate date. It is empty when no replacement applies. A missing original customer appears as NaN or <NA> depending on the source dtype. Read audit values as text. Parse price strings directly with Decimal if needed. No monetary fact file is exported.

## Raw workbook columns

| Column | Assessment meaning | Phase 1 treatment |
|---|---|---|
| `Invoice` | Invoice identifier. A leading `C` indicates cancellation. | Read as supplied; inspected for cancellation patterns. |
| `StockCode` | Product or charge code. | Read as supplied; checked against non-product codes ignoring case. |
| `Description` | Human-entered description. | Read as supplied; missing values counted. |
| `Quantity` | Units on the line, possibly negative. | Inferred by pandas and inspected for negative values. |
| `InvoiceDate` | Transaction timestamp. | Parsed for date range and historical FX coverage. |
| `Price` | Unit price in GBP. | Inferred by pandas and inspected for zero or negative values. |
| `Customer ID` | Customer reference, often blank. | Missing and distinct non-null counts reported. |
| `Country` | Customer country. | Unique values checked against the reference mapping. |

## Reference CSVs

| File | Columns observed in supplied file | Purpose |
|---|---|---|
| `country_region.csv` | `country_raw`, `country_name`, `region` | Map source country names to names and regions. |
| `fx_rates_gbp_usd.csv` | `rate_date`, `from_currency`, `to_currency`, `rate` | Daily GBP to USD rates. Missing market dates require the most recent prior rate in R7. |
| `non_product_codes.csv` | `stock_code`, `reason`, `treatment` | Identify postage, fees, or adjustments that are not products. |

Phase 1 records actual dtypes, missing counts, and reference row counts in `reports/DATA_EXPLORATION.md`.

## MySQL warehouse fields

All seven tables use InnoDB and utf8mb4_0900_bin. See [schema](../sql/schema.sql) for the complete column order and constraints.

| Table | Primary key | Grain and fields |
|---|---|---|
| dim_customer | customer_key | One unique integer customer_id. is_placeholder identifies -1. |
| dim_product | product_key | One exact text stock_code. canonical_description uses the most frequent nonblank title. is_non_product and optional non_product_reason come from R4. |
| dim_country | country_key | One country_raw. country_name and region follow R8. |
| dim_date | date_key | One calendar_date (DATE). Day, month number and name, quarter, year, year-month, ISO weekday and weekend are calendar attributes. |
| fact_invoice_line | fact_key | Unique source_id with source_sheet and excel_row. Four required dimension keys reference the primary keys above. invoice_number is text. invoice_timestamp is DATETIME(6). original_description can be null. Signed INT quantity, DATE fx_rate_date, amounts and flags follow Phase 2. |
| data_quality_issue | issue_key | One event per source_id, rule_number and issue_type. Retains the source address, invoice, stock code, classification, reason, action_taken and two text values. Empty corrected_value means no replacement. |
| etl_run_log | run_id | One UUID in hex per attempt. UTC times, elapsed and load seconds, status, raw, duplicate, rejected, transformed fact and event counts, sanitized error and SQL validation JSON. Failed attempts can have partial counts. |

| Column | Observed min | Observed max | Observed scale | SQL type |
|---|---:|---:|---:|---|
| unit_gbp | 0 | 38970 | 3 | DECIMAL(16,4) |
| gross_gbp | -168469.60 | 168469.60 | 3 | DECIMAL(20,4) |
| fx_rate | 1.4269 | 1.6687 | 4 | DECIMAL(12,6) |
| gross_usd | -264295.108480 | 264295.108480 | 7 | DECIMAL(28,10) |

USD allows the combined GBP and FX fractional widths. Excess scale fails before loading. Strict mode rejects overflow. SQL checks each stored multiplication and compares exact totals before formatting cents.
