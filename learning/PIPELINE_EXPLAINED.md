# The Pipeline in Simple Words

## Follow one sale from Excel to a response

Start with the untouched two-sheet workbook. The other three files tell us which codes are charges, how many dollars a pound bought on each trading day and how countries group into regions. `python -m pipeline.run` opens a run log, checks these lookups, reads both sheets and gives every line an address such as `Year 2009-2010:2`.

Take the **synthetic Sunday test**. Three units cost GBP 0.10 each. R1 keeps a single copy. R2 finds a normal positive sale. R3 keeps buyer 123. R4 recognizes a product. R5 accepts the positive price. R6 gives GBP 0.30. On Sunday 6 March 2011, R7 uses Friday's test rate of 1.5 and records Friday's date. That gives USD 0.45. Monday's 1.9 is in the future. R8 maps UK to United Kingdom and Europe in this fixture. The fallback produces an audit event even though the sale is valid.

Next, Python checks the counts and arithmetic inputs. The loader sends batches of rows to MySQL. Each line points to four descriptions of the sale — who, what, where and when. SQL recalculates checks before commit. A mismatch rolls back the replacement. Repeating the same inputs produced the same measured totals while adding a new run log entry.

A browser asks FastAPI for a month. MySQL groups the eligible rows and sends back small totals. For example, December 2010 had 1,885 eligible invoices and 341,554 net product units.

## What happens on GitHub?

The workflow is a recipe for a temporary Ubuntu machine. A push to main, a pull request into main or a manual start tells it to install Python 3.10 and the requirements, then run pytest. The test above creates its own data. Other tests use SQLite to check rollback and responses. The job has no workbook or MySQL service. A successful run would establish that these examples passed on that commit. Use the separate MySQL verifier to check actual sales.

## Phase 4 API

An API is a way for one program to ask another for information. REST is a style of designing these conversations around resources and standard HTTP methods. GET reads information. POST commonly submits new data. This project only needs GET.

The pipeline reads two Excel sheets, removes exact copies, flags returns and stock losses, handles missing customers, marks charges, checks prices, computes GBP, applies historical FX and maps countries. It saves facts, dimensions and audit events in MySQL. A web request reads this saved work without reopening Excel.

An endpoint pairs a method with a path. In GET /customers/12370/summary the path parameter 12370 identifies the buyer. In /products/top?month=2011-03&limit=5 the query parameters after the question mark select a month and list size.

1. Health asks MySQL to return 1. That checks a real connection.
2. Customer summary sorts history to find the latest country and separately totals eligible invoices. Austria and Cyprus both appear for 12370. Cyprus was latest.
3. Products groups eligible lines by exact code and canonical name, sorts by full USD totals and takes the requested number.
4. Monthly KPIs select dates up to the first day after the end month, group by month and count distinct invoices. A cancellation reduces units when its product quantity is negative. Postage can add revenue without adding a product unit.
5. Quality counts log entries per rule. One row can trigger several rules, so 456,342 events affected 436,208 rows.

MySQL can filter and group near the stored data. For the March example Python receives five rows. Transferring a million lines first would cost network time and Python memory.

## How the data reaches MySQL in Phase 3

A data warehouse stores history in a form that makes questions easier to answer. Imagine asking how much product 22423 sold in March 2011. The fact table holds the numbers for each line. A dimension describes one thing about a line. Four dimensions answer who, what, where and when. Draw them around the fact table and you have a star schema. A single place for each product name keeps spelling differences from splitting a sales total.

1. A primary key identifies one row. A business key comes from the data, such as stock code 22423. We give that product a short integer called a surrogate key. Each sale stores this number as a foreign key. MySQL checks that it points to a real dimension row.
2. An index keeps keys in an ordered structure. MySQL can look up the date range 20110301 to 20110331 instead of checking every month. Extra indexes take space and slow down inserts. We index the fields we expect to search or join.
3. Python Decimal and MySQL DECIMAL keep decimal digits. For example, a GBP amount with three places times a four-place rate can need seven places. We keep those digits until after summing.
4. SQLAlchemy opens a connection and controls the transaction. PyMySQL sends the SQL and values to MySQL. We hand it up to 5,000 rows at a time. That reduces calls and avoids building a second list of a million lines.
5. A transaction is one unit of work. We remove the old facts before their parents, then add the new parents before the facts. We check the new numbers while we can still undo the changes. Commit makes the whole change permanent. Rollback cancels the changes, including the deletes.
6. Idempotency means that repeating the job with the same workbook leaves the same warehouse results. Full replacement prevents old sales piling up. A unique source address also stops a second copy of the same address in one load. Each run still adds a history entry.

## Walking through the Phase 2 run

Extract means reading the inputs. Transform means making the rows useful and checking the result. Phase 2 produced the local results used to check the MySQL load.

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
3. **R3, missing customer IDs.** Keep a line whose `Customer ID` is blank because it can be a cash sale. Use one placeholder customer for storage and exclude that placeholder from per-customer counts.
4. **R4, non-product codes.** If `StockCode` is `post` and the reference list contains `POST`, match without case sensitivity. Keep and mark the line, then leave it out of product revenue.
5. **R5, odd prices.** Keep a line priced at `0` as a free sample but do not count it as revenue. Reject and log a line priced at `-1.00`.
6. **R6, line total.** Multiply quantity by unit price. For example, `3 × £2.50 = £7.50`. Use decimal money types and round to two decimal places only at the end.
7. **R7, USD conversion.** Use the rate on the invoice date. If the date is a weekend with no rate, use the latest earlier rate and record that rate's date. Never take tomorrow's rate for today's sale.
8. **R8, country and region.** Use the provided mapping. If it says `Unknown`, keep `Unknown`. Do not guess or remove the row.

## How MySQL fits with the API

MySQL stores cleaned sales in fact and dimension tables. FastAPI exposes selected database queries as HTTP endpoints.

## Project flow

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
- **Phase 3, MySQL design and loading.** Create tables and load data safely so reruns do not duplicate rows.
- **Phase 4, FastAPI.** All five read-only endpoints passed live verification.
- **Phase 5, quality and submission.** Local verification and documentation completed. GitHub execution is pending.
