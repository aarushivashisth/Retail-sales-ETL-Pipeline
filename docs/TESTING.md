# Testing and Verification

## Phase 5 verification

| Check | Actual result | Scope |
|---|---|---|
| `python -m pytest -q` on Windows, Python 3.10.0 | 44 passed in 6.14 s | Original 42 plus extreme months and oversized IDs |
| Temporary copy of api, pipeline, sql and tests with the same interpreter and installed dependencies | 44 passed in 4.89 s | No .env, data directory or live database needed |
| `python -m pip check` | No broken requirements | Existing environment only |
| `python -m api.database` | SELECT 1 returned 1 in retail_sales_db | Connection only |
| `python -m tests.verify_api` | All comparisons and statuses passed | Read-only TestClient requests with MySQL, including both monthly comparisons |
| Full warehouse replacement | Two historical loads matched | No Phase 5 refresh |
| [GitHub Actions](../.github/workflows/ci.yml) | Pending | Ubuntu, Python 3.10, pip cache keyed by requirements, 10-minute timeout, read-only contents |

Each pytest run emitted one Starlette TestClient deprecation warning for the AnyIO BlockingPortal alias. No warning was suppressed. SQLite tests use synthetic tables and adapt driver syntax for rollback. They cannot establish MySQL precision, server crash recovery or production performance. No fresh dependency installation, Linux execution, production load test or real crash test was performed locally.

Pushes to main, PRs targeting main and manual dispatch install requirements and run pytest. The separate verify_api module is outside pytest discovery. CI excludes private inputs, warehouse refresh and live verification. Earlier test counts below are historical.

## Phase 4 API

Run `.\.venv\Scripts\python.exe -m pytest -q` with no workbook or database. The 21 original cases and 21 API cases passed. tests/test_api.py executes route SQL on small SQLite tables through a dependency override. It checks tied timestamps, numeric row order, case variants, exclusions, December rollover, limits, invalid inputs and empty sets. Injected exceptions test sanitized 503 and 500 responses.

Run `.\.venv\Scripts\python.exe -m tests.verify_api` separately against the loaded assessment snapshot. TestClient uses the real pool. Alternate SQL checks buyer 12370 and two months with and without Western Europe. Phase 3 figures check rankings, audit totals and December revenue. [Actual requests and results](../reports/API_VERIFICATION.md) include the documentation routes and the dependency warning.

## Phase 3 verification

Both full MySQL 8.0.45 runs passed. The log contains two successful attempts. The second audit SHA-256 matched the first and Phase 2. Both SQL snapshots matched across all reported checks, including 1,033,031 distinct source addresses, 456,342 events, 10,409,774 signed units and the exact March ranking. See the [load report](../reports/DATABASE_LOAD_SUMMARY.md) for the complete comparison.

| Attempt | Load seconds | Elapsed seconds through report preparation |
|---|---:|---:|
| Empty database | 206.285 | 394.19 |
| Full replacement | 833.034 | 996.27 |

An independent read of the first committed snapshot found 1,033,031 distinct fact addresses, 456,342 events on 436,208 addresses and unrounded net sales of GBP 19014209.8380 and USD 30014787.7346500000. Both European Community and Unspecified retained Unknown geography. Run these checks to see why exact code identity and transaction-level geography matter.

```sql
SELECT COUNT(DISTINCT stock_code) AS exact_codes,
       COUNT(DISTINCT LOWER(stock_code)) AS folded_codes,
       SUM(canonical_description='[No description]') AS unnamed
FROM dim_product;

SELECT COUNT(*) AS customers_with_multiple_countries FROM (
    SELECT customer_key FROM fact_invoice_line JOIN dim_customer USING (customer_key)
    WHERE NOT is_placeholder
    GROUP BY customer_key HAVING COUNT(DISTINCT country_key) > 1
) AS buyers;
```

Run from the repository root after following the README. The first command only uses synthetic data. The final two commands are full integration runs on the dedicated assessment database and replace the project warehouse in a transaction.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m api.database
.\.venv\Scripts\python.exe -m pipeline.run
.\.venv\Scripts\python.exe -m pipeline.run
```

All 21 tests passed in 3.57 seconds. The 16 original tests were unchanged. Five new tests check case and whitespace, canonical names, a continuous calendar, placeholder mapping, foreign keys, Decimal preservation, excess fractional digits and rollback. The rollback test puts a marker into each of six in-memory SQLite tables, forces validation to fail after replacement and checks that every marker survived. It does not simulate a server crash or deliberately fail the real MySQL warehouse.

In MySQL Workbench select retail_sales_db and run [validation SQL](../sql/validation_queries.sql). Check the [two snapshots](../reports/DATABASE_VALIDATION.md), [timings](../reports/DATABASE_LOAD_SUMMARY.md) and [business totals](../RESULTS.md). SQL groups only rules with events. The report fills missing R6 with zero. This read-only query shows the run history.

```sql
SELECT run_id, status, raw_count, duplicate_count, rejected_count,
       fact_count, event_count, duration_seconds, load_seconds
FROM etl_run_log ORDER BY started_at;
```

The first run committed 1,033,031 lines and 456,342 events. SQL reported zero duplicates, orphans, invalid amounts, negative prices or future FX dates. The local audit SHA-256 matched Phase 2. The production checks compare exact decimal sums and March codes in ranking order. The comparison also includes signed units, Excel row sum and XOR of CRC32 identifiers. These are aggregate checks and do not establish byte-for-byte identity of every column.

## Phase 2 verification

The repeat run passed in 144.23 seconds. Both runs produced the same stage counts, revenues, rankings and audit CSV SHA-256 digest `EA4EB301F0EE2612008237DD69A33E8D6FD631EB0B5F560BC11DA594FD56FE96`. The run ID and timing changed. This verifies local replacement only. See Phase 3 above for the separate MySQL check.

Run from the repository root with the installed Python 3.10 virtual environment.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pipeline.run
```

The expanded suite passed **16 tests in 2.65 seconds**. Tests use temporary miniature workbooks and CSVs, in-memory transactions, small reference tables and an in-memory CSV sink. They need neither assessment data nor MySQL. They check worksheet identity and literal text, missing sheets, reference headers and uniqueness, all eight rules, a deliberately broken R7 count, future-rate detection, missing coverage, signed revenue and rounding.

The first full run passed validation in 141.42 seconds. The production checks require unique source IDs, no remaining exact duplicates, disjoint R2 flags, populated customer and location fields, finite Decimal values, nonnegative prices, positive rates, valid rate dates and row reconciliation after every stage.

### Reconciling with exploration

An independent CSV scan matched the 456,342 logged events to 436,208 distinct source IDs. Each duplicate event identifies its retained row. Counting how many copies pointed to each classified row explained the following differences.

| Measure | Raw | Copies removed | At rule |
|---|---:|---:|---:|
| Cancellations | 19,494 | 390 | 19,104 |
| Write-offs | 3,457 | 64 | 3,393 |
| Missing customers | 243,007 | 7,856 | 235,151 |
| Non-products | 5,786 | 112 | 5,674 |
| Zero prices | 6,202 | 188 | 6,014 |
| Negative prices | 5 | 0 | 5 |

These categories overlap. All five price rejections also had an R3 event. All 3,393 write-offs had an R5 zero-price event. The final count is 1,067,371 minus 34,335 minus 5, or 1,033,031. The two Phase 2 results files matched byte for byte, as did the execution summary and ignored log. Phase 4 API checks are recorded above.

## Phase 1 checks (completed)

The manual MySQL connection check passed. The developer reported this terminal output from `python -m api.database`.

```text
SELECT 1 returned 1; current database is 'retail_sales_db'.
```

This confirms that MySQL answered the query and the expected database was selected. The check did not test table creation or data loading.

The current implemented checks are manual commands:

```powershell
.\.venv\Scripts\python.exe -m pipeline.explore
.\.venv\Scripts\python.exe -m api.database
git check-ignore -v .env .venv\Scripts\python.exe data\raw\online_retail_II.xlsx data\reference\country_region.csv Data_Engineering_Assessment_Junior.pdf
```

The database command requires a manually configured `.env` and an available MySQL server. It performs only read-only `SELECT` statements. The exploration command requires the original Excel workbook and all three reference CSVs at the documented paths.

Phase 1 used manual checks. Phase 2 added the automated tests and validation described above. The workflow is now configured. Remote execution remains pending.
