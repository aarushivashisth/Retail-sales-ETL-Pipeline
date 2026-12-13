# Data Dictionary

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
| `fx_rates_gbp_usd.csv` | `rate_date`, `from_currency`, `to_currency`, `rate` | Daily GBP to USD rates. Missing market dates require a prior rate in planned R7. |
| `non_product_codes.csv` | `stock_code`, `reason`, `treatment` | Identify postage, fees, or adjustments that are not products. |

Phase 1 records actual dtypes, missing counts, and reference row counts in `reports/DATA_EXPLORATION.md`.
