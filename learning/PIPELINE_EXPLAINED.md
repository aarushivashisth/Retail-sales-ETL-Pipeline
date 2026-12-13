# The Pipeline in Simple Words

## Walking through the Phase 2 run

Extract means reading the inputs. Transform means making the rows useful and checking the result. Load will mean writing them to MySQL. Today the command stops at local reports.

1. `transactions` uses pandas with openpyxl. Excel row 1 holds headings, so the first sale has the address `Year 2009-2010:2`. The same row number on sheet two gets a different address. concat stacks the sheets. The original workbook stays available for checking.
2. **R1** `deduplicate` compares all eight original columns. If we compared the address too, every copy would look unique. It records both addresses and keeps the first line so repeated sales do not inflate totals.
3. **R2** `classify` checks the C prefix first. It checks negative units only for other invoices when marking stock write-offs. This keeps inventory losses separate from customer returns.
4. **R3** `customers` stores -1 in a new integer column for missing IDs. We keep the sale and can still see the blank in the original column. Counting -1 as one buyer would combine many different people.
5. **R4** `non_products` looks up charges such as POST. A shipping charge can affect sales, but it should never win a product ranking.
6. **R5** `prices` marks free samples and rejects negative unit prices. Negative units with positive prices are valid. A single line can already have a customer event before its price is checked.
7. **R6** `gross` multiplies units by Decimal prices. A binary float stores an approximation of 0.1. Decimal built from the text "0.1" gives exactly 0.3 for three units. We keep fractions of a cent until all lines have been added.
8. **R7** `convert` removes the time for lookup only. It finds each different day in a sorted list. The pandas pad option takes the same day or moves back. If Sunday is missing and Friday is the last available day, Sunday uses Friday even when Monday is closer. Position -1 means no history. We stop before Python can interpret -1 as the last item. Multiply each line by its own rate before adding USD.
9. **R8** `geography` looks up names and regions. EIRE becomes Ireland. Unspecified becomes Unknown. A completely new key stops the run so we can investigate.
10. Validation checks duplicate keys, IDs, prices, flags, dates, money types, mappings and counts. Only R1 and R5 may reduce the count. After validation, the program adds eligible lines, groups March products by code and sorts by revenue.
11. Open the execution summary first. Check the status and compare the run ID with RESULTS.md. Use the local issues CSV to look up the original sheet and row. A run ID changes every time. A source ID stays the same while the workbook stays the same.

The examples and diagram below show how these steps fit into the full project.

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

## Quick examples

These are illustrations of the assessment rules.

1. **R1, exact duplicates.** If the same complete invoice line appears twice, keep the first and report the extra copy. A difference in even one business field keeps both lines.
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
    A --> W[Original raw audit file]
    T --> R[Issue records and reports]
    T --> M[MySQL fact and dimension tables]
    M --> F[FastAPI endpoints]
    F --> U[Health, customer, product, KPI and quality answers]
```

## Project phases

- **Phase 1, setup and exploration (completed).** We inspected the source files, protected credentials and private inputs, measured raw data characteristics, and manually verified the MySQL connection to `retail_sales_db`.
- **Phase 2, ETL and data quality.** Apply the eight rules, test, validate and report locally.
- **Phase 3, MySQL design and loading.** Create tables and load data safely so reruns do not duplicate rows. Planned.
- **Phase 4, FastAPI.** Build and verify the requested read-only API endpoints. Planned.
- **Phase 5, quality and submission.** Extend tests and validation, add CI, reconcile results and finish documentation. Planned.
