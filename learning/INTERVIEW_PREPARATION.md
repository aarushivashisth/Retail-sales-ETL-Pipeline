# Interview Preparation

## 30-second introduction

I built a **retail sales pipeline** that combines over a million invoice lines from two Excel sheets. It applies eight cleaning rules, records issues by source row and converts GBP to USD using historical rates. I loaded a **MySQL star schema** twice to check repeatability and verified five **FastAPI** endpoints against SQL. The hardest part was distinguishing returns from inventory losses.

## Two-minute walkthrough

The business question was how much the retailer sold, by month, customer and product. The workbook had duplicate lines, missing buyers, stock adjustments and weekend sales. I kept the workbook unchanged and linked every line to its sheet and row. That lets me explain a number by going back to the source.

I read both sheets with pandas and used the supplied CSVs for charges, exchange rates and geography. I kept the first exact copy, then checked the invoice prefix before looking at negative quantities. That separated 19,104 cancellation lines from 3,393 write-offs. Cash sales contributed to revenue without appearing as one huge customer. I kept postage out of product rankings and recorded every rejected price.

For money I used **Decimal**. I looked up a rate on or before each invoice day, stored the actual date used and rounded after adding the amounts. Python checked counts at each step. Of 1,067,371 lines, 34,335 were duplicate copies and five more had negative prices. That left 1,033,031 facts.

I loaded the dimensions, facts and audit events in batches inside one transaction. I compared SQL results with Python before committing. A second load matched the first on the measured totals. FastAPI then used parameterized SQL to return summaries. I tested small examples offline and checked real MySQL responses separately. For instance, December 2010 revenue came to GBP 746,723.61. The GitHub workflow runs the offline suite, and its remote status still needs verification.

## Questions to rehearse

- **R1 — Why compare eight fields?** A buyer can order the same item twice. I remove a copy only when every original field matches, including the timestamp.
- **R2 — What if a C invoice has positive units?** It is still a cancellation. I preserve the sign. Only negative units without C flag a write-off.
- **R3 — Why reserve -1?** A single key keeps cash facts linked while excluding anonymous purchases from buyer counts.
- **R4 — Does postage disappear?** It stays in eligible overall sales. I exclude it from product totals and units.
- **R5 — Why two treatments?** Zero represents a retained sample. A negative price is a logged rejection.
- **R6 — Why avoid float?** Binary approximations can change totals. I use Decimal and MySQL DECIMAL and round the aggregate.
- **R7 — Why use pandas pad?** On a sorted index it finds the latest rate at or before the date. I reject a missing predecessor before indexing.
- **R8 — Why keep Unknown?** The reference explicitly maps European Community and Unspecified there. The raw country remains available.
- **Why a Python generator?** `facts` yields one tuple at a time. `islice` takes batches of 5,000 without creating a second full list. The DataFrame still needs memory.
- **Why a star schema?** The fact holds measures and four keys. Dimensions give reusable customer, product, geography and calendar details for SQL grouping.
- **What does idempotency mean here?** Reloading unchanged inputs preserves the measured warehouse results. The attempt log grows. Full replacement simplifies correctness but makes a repeat slower.
- **What did GitHub Actions prove?** Remote execution is pending. The workflow installs dependencies and runs offline pytest on Ubuntu. I verified 44 tests locally, including a data-free copy.
- **What remains untested?** Production load and real MySQL crash recovery. I tested rollback by forcing a reconciliation failure in SQLite.
- **How did AI help?** Codex helped draft code, tests and documentation and run checks. I can demonstrate the evidence by tracing the weekend fixture, transaction boundary and independent API comparisons.

## Phase 4 API

**Why count distinct invoices?** One invoice may contain ten products. COUNT(*) would count ten lines. COUNT(DISTINCT invoice_number) counts one invoice. A cancellation with its own number also counts.

**Why can region counts add up to more than the overall count?** A shared invoice can appear once in each region. Without a region filter it counts once in that month.

**Why sort before rounding?** Two different totals can look equal at two decimal places. SQL sorts the exact sums first and uses ascending stock code for real ties.

**How do you keep requests safe?** Bind values separately, validate dates, cap output at 100 products and keep raw errors private. HTTP 200 means success, 404 means no such buyer, 422 means invalid input, 503 means database unavailable and 500 means an unexpected failure.

**How did you test it?** Unit tests isolate behavior with controlled inputs. Our offline route tests also exercise SQL on tiny tables using a replacement connection. An integration test uses the real MySQL driver, tables and app together. TestClient sends a request directly to FastAPI, so neither check needs a running web server.

**How did you check the result independently?** The API adds stored USD values. The verification query recalculates each amount from quantity, GBP price and FX rate before summing. Both gave USD 6821.98 for buyer 12370.

## Phase 3 interview questions

**What is the grain of your fact table?**

One retained line from a specific sheet and Excel row. An invoice can contain many lines. Counting the rows gives a line count. Counting distinct invoice numbers answers a different question.

**Why does the country key sit on the fact?**

The database showed 13 known customers with multiple country values. A country on each line preserves history. A summary can look at the latest line and use the source position to break timestamp ties.

**Why keep both an original and a canonical description?**

The original tells me what was typed. The most frequent trimmed name makes a useful label. I group by exact stock code, choose the alphabetically first name on a tie and keep unnamed products too.

**Why do you ignore case for one operation and preserve it for another?**

R4 asks whether a code appears on a list of charges. Both M and m qualify. The product key answers a different question about which exact code appeared. For example, 85099B and 85099b both occur. Lowercasing every code would reduce 5,305 codes to 5,132.

**Why use DELETE instead of TRUNCATE?**

In MySQL, TRUNCATE can commit a transaction. InnoDB can undo our DELETE if validation fails. The trade-off is a larger undo log and a slower repeat run.

**How do you know the load worked?**

I compare SQL counts, line arithmetic, date checks, foreign keys, exact currency totals and the March ranking with Python. I run the same job again and compare saved results including checksums. Checksums can collide, so I use several measures. The log grows because two attempts happened.

**Can I join all issues to sales and then add revenue?**

One line can have several issues. A join would repeat that line. I aggregate issues by source first or use EXISTS when I only need to know whether an issue exists.

**Why keep a separate log?**

The warehouse answers business questions. The log says when a load started, how long it ran and whether it succeeded. A failed refresh is rolled back before recording the failure separately.

## Phase 2 walkthrough

**How would you summarize the transformation stage?**

I read two Excel sheets as one sales history. I kept each original row address and applied eight rules in order. I logged changes and checked that only duplicates and invalid prices reduced the count. I then reported sales in GBP and USD. I can trace the results back to the workbook. The MySQL load uses those same rules.

**Why does rule order matter?**

If I filled missing IDs before checking for copies, I would be comparing edited values. If I counted cancellations before R1, I would report 390 extra lines. I check duplicates on the original eight fields first.

**What makes an invoice a cancellation?**

Its first character is C. A normal invoice with negative units is a stock write-off. In this run there were 19,104 cancellation lines and 3,393 write-offs after R1. These are line counts. One invoice can have many lines.

**Why can product revenue be higher than total sales?**

Non-product transactions can be negative. In December 2010 product sales were GBP 758,167.09 and overall net sales were GBP 746,723.61. The eligible non-product lines reduced the total by GBP 11,443.48. I use the original sign.

**How do you prove you did not lose weekend sales?**

I compare the row count before and after conversion. I also check the source dates. R7 kept 1,033,031 rows and used an earlier rate for 133,419 of them. A normal inner join could discard a date that has no rate.

**Why avoid rounding each line?**

Small differences add up. Two amounts of 0.005 each add to 0.010. Rounding each half up first would give 0.02. I add Decimal values and round the total once.

**How does the audit help?**

For example, Excel row 179405 on Year 2009-2010 had price -53594.36. I can find its negative-price event and its earlier placeholder event using the same source ID. That explains why events outnumber affected rows.

**What is the difference between a unit test and run validation?**

In a test I choose small inputs and know the answer. For example, I put rates on Friday and Monday and check Sunday takes Friday. With pytest.raises I check that a missing earlier rate causes an error. Validation checks the real workbook every time it runs. It stops publication when a rule breaks.

**Why use a lookup instead of repeatedly scanning a CSV?**

Many invoices share a day. I find the answer once per day and use pandas map to copy it to all corresponding lines. Each line gets one answer. This also prevents multiple matches from creating extra rows.

**What would you check before reusing these numbers?**

I would check the run status, compare IDs on the reports and confirm which revenue filter is needed. Local output replacement is separate from proving that a database can be loaded twice safely.

## Phase 1 interview notes

## What does this project do?

It reads retail data, cleans it, loads MySQL and serves sales and data-quality reports through FastAPI.

## What is ETL?

ETL means Extract, Transform, Load. Extract reads source files, Transform applies rules and records data-quality decisions, and Load stores the prepared result in a database.

## Why are there two workbook sheets?

The assessment provides two financial-year sheets that together represent the transaction history. Phase 1 reads both and combines them in memory for exploration. It does not alter the workbook.

## Why use pandas?

Pandas reads Excel and CSV tables into DataFrames. I used it to inspect columns and types, count missing values and duplicates, compare reference values, and calculate date ranges.

## How do you tell cancellation lines from stock write-offs?

The assessment defines an invoice number beginning with `C` as a cancellation. A negative quantity on another invoice is counted separately. Negative quantity alone does not mean cancellation.

## How does the script match non-product codes?

It removes surrounding whitespace and case-folds the source stock codes and listed codes. That lets values like `post` and `POST` match.

## Does exploration change any source records?

No. It reads source data into memory and writes a separate Markdown report. It does not clean, reject, deduplicate, or save transformed rows.

## Why keep recruiter data out of Git?

The repository is public and permission to redistribute the workbook and supplied CSVs is unknown. `.gitignore` keeps local copies out of accidental commits. The README tells reviewers where to place their authorized files.

## Why use a virtual environment?

It keeps this project's package versions isolated from other Python projects. I invoke its Python executable directly so PowerShell activation policy is not needed.

## Why SQLAlchemy and PyMySQL?

SQLAlchemy builds the connection engine and safely formats the URL with `URL.create()`. PyMySQL is the Python driver that communicates with the MySQL server.

## How are database credentials handled?

The student copies `.env.example` to ignored `.env` and fills credentials locally. `python-dotenv` loads those values. The connection module does not display the password.

## What does the database check do?

It runs `SELECT 1` to confirm a query works and `SELECT DATABASE()` to identify the selected database. It does not create or alter tables.

## What remains after Phase 2?

Phase 3 added the warehouse and repeatable load. Phase 4 added and verified FastAPI. Phase 5 added CI. Remote execution is pending.
