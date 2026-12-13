# Data Dictionary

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
