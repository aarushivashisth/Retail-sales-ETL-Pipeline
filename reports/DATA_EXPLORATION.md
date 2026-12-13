# Preliminary Raw-Data Exploration

These are preliminary raw-data statistics. The script reads source records for inspection and does not clean, reject, deduplicate, or persistently alter them.

## Workbook

- File: `online_retail_II.xlsx`
- Actual sheets: `Year 2009-2010`, `Year 2010-2011`
- Required sheets: `Year 2009-2010`, `Year 2010-2011`
- Rows by sheet:
  - `Year 2009-2010`: 525461
  - `Year 2010-2011`: 541910
- Combined rows: 1067371
- Original columns: `Invoice`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `Price`, `Customer ID`, `Country`
- Inferred pandas dtypes:
  - `Invoice`: object
  - `StockCode`: object
  - `Description`: object
  - `Quantity`: int64
  - `InvoiceDate`: datetime64[ns]
  - `Price`: float64
  - `Customer ID`: float64
  - `Country`: object
- Missing values by column:
  - `Invoice`: 0
  - `StockCode`: 0
  - `Description`: 4382
  - `Quantity`: 0
  - `InvoiceDate`: 0
  - `Price`: 0
  - `Customer ID`: 243007
  - `Country`: 0
- Invoice date range: 2009-12-01 to 2011-12-09

## Preliminary line counts

- Exact duplicate rows across the original eight columns, counting extra copies: 34335
- Cancellation lines, invoice starts with C: 19494
- Negative-quantity lines on non-cancellation invoices: 3457
- Missing customer IDs: 243007
- Zero-price lines: 6202
- Negative-price lines: 5
- Non-product stock-code lines matched case-insensitively: 5786
- Matched non-product codes: ['ADJUST', 'AMAZONFEE', 'BANK CHARGES', 'C2', 'D', 'DOT', 'M', 'POST', 'S', 'TEST001', 'TEST002']
- Distinct stock codes: 5305
- Distinct non-null customer IDs: 5942
- Unique non-null country values: ['Australia', 'Austria', 'Bahrain', 'Belgium', 'Bermuda', 'Brazil', 'Canada', 'Channel Islands', 'Cyprus', 'Czech Republic', 'Denmark', 'EIRE', 'European Community', 'Finland', 'France', 'Germany', 'Greece', 'Hong Kong', 'Iceland', 'Israel', 'Italy', 'Japan', 'Korea', 'Lebanon', 'Lithuania', 'Malta', 'Netherlands', 'Nigeria', 'Norway', 'Poland', 'Portugal', 'RSA', 'Saudi Arabia', 'Singapore', 'Spain', 'Sweden', 'Switzerland', 'Thailand', 'USA', 'United Arab Emirates', 'United Kingdom', 'Unspecified', 'West Indies']

## Reference files

| File | Columns | Rows |
|---|---|---:|
| `country_region.csv` | `country_raw`, `country_name`, `region` | 43 |
| `fx_rates_gbp_usd.csv` | `rate_date`, `from_currency`, `to_currency`, `rate` | 581 |
| `non_product_codes.csv` | `stock_code`, `reason`, `treatment` | 12 |

## Reference checks

- Exchange-rate date range: 2009-10-30 to 2012-01-31
- Source country values missing from the mapping: []
- Source country values mapped to `Unknown`: ['European Community', 'Unspecified']
- Valid invoice dates with an exact or prior historical FX rate: 1067371
- Valid invoice dates with no exact or prior historical FX rate: 0
- Repeated reference-key rows:
  - `country_region.csv`: 0
  - `fx_rates_gbp_usd.csv`: 0
  - `non_product_codes.csv`: 0
- Reference keys with conflicting values:
  - `country_region.csv`: 0
  - `fx_rates_gbp_usd.csv`: 0
  - `non_product_codes.csv`: 0

## Other unusual patterns

- `blank_descriptions`: 4382
- `blank_stock_codes`: 0
- `non_numeric_quantities`: 0
- `non_numeric_prices`: 0
- `zero_quantity_lines`: 0
- `blank_invoice_numbers`: 0

## Interpretation notes

- Historical FX coverage counts invoice dates that have an exact rate or at least one earlier rate. This checks date coverage without applying conversion or changing rows.
- Duplicate reference keys are counted using `rate_date`, `country_raw`, and `stock_code` as the respective keys. Conflicts mean repeated keys have different non-key values.
- The exact-duplicate count reports the number of extra copies beyond the first occurrence.
- No ETL cleaning rule has been applied in this exploration phase.
