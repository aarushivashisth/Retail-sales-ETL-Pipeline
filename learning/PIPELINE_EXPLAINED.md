# The Planned Pipeline in Simple Words

## Why this project exists

A shop's sales data arrives in a workbook with two years of transactions. Real data has repeated lines, cancellations, missing customer IDs, unusual prices, non-product charges, and country and date details that need careful handling. This project is meant to turn those source files into dependable data that can answer business questions.

## What ETL means

ETL means **Extract, Transform, Load**.

- **Extract** means read the workbook and reference CSV files.
- **Transform** means apply the assessment's cleaning and business rules in order, while recording every correction or rejection.
- **Load** means store the prepared records in MySQL so applications can query them.

## Four input files

1. `online_retail_II.xlsx` contains the transaction rows in sheets `Year 2009-2010` and `Year 2010-2011`.
2. `country_region.csv` maps source country names to a tidy country name and region.
3. `fx_rates_gbp_usd.csv` contains daily GBP to USD exchange rates. Weekends and holidays can be absent.
4. `non_product_codes.csv` lists codes for postage, fees, or adjustments rather than products.

These recruiter-provided files belong in `data/raw/` and `data/reference/` as described in the README. They are excluded from this public repository unless redistribution is allowed.

## The eight planned cleaning rules

These examples explain the assessment rules. Phase 1 has not implemented the cleaning.

1. **R1, exact duplicates.** If the same complete invoice line appears twice, keep one in the later ETL and report the extra copy. Never remove an almost-duplicate silently.
2. **R2, cancellations and negative quantities.** Invoice `C536379` is a cancellation because its invoice starts with `C`. Quantity `-2` on invoice `536380` is a negative-quantity line on a normal invoice, so flag it separately as a stock write-off.
3. **R3, missing customer IDs.** Keep a line whose `Customer ID` is blank because it can be a cash sale. Later, use one placeholder customer for storage and exclude that placeholder from per-customer counts.
4. **R4, non-product codes.** If `StockCode` is `post` and the reference list contains `POST`, match without case sensitivity. Keep and mark the line, then leave it out of product revenue.
5. **R5, odd prices.** Keep a line priced at `0` as a free sample but do not count it as revenue. Reject and log a line priced at `-1.00`.
6. **R6, line total.** Multiply quantity by unit price. For example, `3 × £2.50 = £7.50`. Use decimal money types and round to two decimal places only at the end.
7. **R7, USD conversion.** Use the rate on the invoice date. If the date is a weekend with no rate, use the latest earlier rate and record that rate's date. Never take tomorrow's rate for today's sale.
8. **R8, country and region.** Use the provided mapping. If it says `Unknown`, keep `Unknown`. Do not guess or remove the row.

## Why MySQL and FastAPI are planned

MySQL will store cleaned sales in organized tables. Fact and dimension tables make it easier to answer questions such as monthly revenue and top products. FastAPI will expose selected database queries as HTTP endpoints. The database should do the grouping and totals so the API does not load every sales line into Python.

## Planned flow

```mermaid
flowchart LR
    A[Excel workbook, two sheets] --> E[Extract]
    B[Country map CSV] --> T[Transform in assessment rule order]
    C[FX rates CSV] --> T
    D[Non-product codes CSV] --> T
    E --> T
    T --> R[Raw audit copy and issue records]
    T --> M[MySQL fact and dimension tables]
    M --> F[FastAPI endpoints]
    F --> U[Health, customer, product, KPI and quality answers]
```

## Project phases

- **Phase 1, setup and exploration (completed).** We inspected the source files, protected credentials and private inputs, measured raw data characteristics, and manually verified the MySQL connection to `retail_sales_db`.
- **Phase 2, ETL and data quality.** Implement the eight rules in sequence and create repeatable, auditable output. Planned.
- **Phase 3, MySQL design and loading.** Create tables and load data safely so reruns do not duplicate rows. Planned.
- **Phase 4, FastAPI.** Build and verify the requested read-only API endpoints. Planned.
- **Phase 5, quality and submission.** Add logging, automated validation, unit tests, CI, final results, and complete documentation. Planned.
