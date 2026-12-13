# Testing and Verification

## Phase 2 verification

The repeat run passed in 144.23 seconds. Both runs produced the same stage counts, revenues, rankings and audit CSV SHA-256 digest `EA4EB301F0EE2612008237DD69A33E8D6FD631EB0B5F560BC11DA594FD56FE96`. The run ID and timing changed. This verifies local replacement only. MySQL repeat loading is untested.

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

These categories overlap. All five price rejections also had an R3 event. All 3,393 write-offs had an R5 zero-price event. The final count is 1,067,371 minus 34,335 minus 5, or 1,033,031. The two results files matched byte for byte, as did the execution summary and ignored log. Database and API reconciliation remain pending.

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

Phase 1 used manual checks. Phase 2 added the automated tests and validation described above. CI remains pending.
