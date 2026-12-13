# Testing and Verification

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

No automated test cases have been implemented in Phase 1. Unit tests, data validation, and GitHub Actions CI are planned enhancements for later approved work.
