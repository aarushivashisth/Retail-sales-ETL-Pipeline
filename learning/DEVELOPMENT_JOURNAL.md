# Development Journal

## Phase 5 — CI and submission review

The five phases progressed from **input profiling** to **ordered cleaning**, **transactional loading**, **read-only analytics** and **submission checks**. The sections below preserve the earlier commands and results.

The sandbox could not reach the Python 3.10 interpreter behind the virtual environment. Running the same environment with approved local access worked. I checked the original PDF and Git history paths. I added Ubuntu CI and kept the real MySQL verifier separate. The month function already handled year rollover, so I tested its boundaries. I bounded customer IDs to the database integer limit and made the generated report explicit about separate API checks.

| Command in the existing environment | Result |
|---|---|
| `python -m pytest -q` | 44 passed in 6.14 s |
| `python -m api.database` | SELECT 1 returned 1 in retail_sales_db |
| `python -m tests.verify_api` | All five routes, documentation and status checks passed against MySQL |
| `python -m pip check` | No broken requirements |
| `python -E -m pytest -q` in a temporary source copy | 44 passed in 4.89 s without .env or private inputs |

Both suites reported one Starlette warning about AnyIO's deprecated BlockingPortal alias. No full refresh was run in this phase. GitHub still needs to run the workflow after publication.

## Phase 4 API

Read the assessment and checked the loaded database. Kept synchronous routes because the installed driver waits for MySQL. Added read-only SQL, Pydantic models, offline tests and a separate live check.

```powershell
.\.venv\Scripts\python.exe -m api.database
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m tests.verify_api
```

The sandbox could not find the Python installation behind .venv. With access to the installed interpreter SELECT 1 worked. The first pytest run passed 41 tests and failed one. Passing region separately to HTTPX replaced dates already in the URL. Keeping the query together fixed it. All 42 then passed with one Starlette warning.

The live script found matching results for all five routes, including two months of Western Europe sales. It also checked Swagger, ReDoc and the schema. See [the report](../reports/API_VERIFICATION.md). No ETL rerun was needed. Earlier plans below describe the status at each previous phase.

## Phase 3 work

I checked the assessment against the Phase 2 code. A leading C decides cancellation, cash customers keep their sales, zero prices stay visible and product totals exclude listed codes. No cleaning rule needed a change. I kept the workbook as the raw copy.

```powershell
.\.venv\Scripts\python.exe -m api.database
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pipeline.run
Get-FileHash data/processed/issues.csv
.\.venv\Scripts\python.exe -m pipeline.run
```

- The sandbox could not start the base Python. Approved access to the existing interpreter worked. MySQL 8.0.45 showed an empty retail_sales_db before setup.
- The database default ignores case. A comparison with utf8mb4_0900_bin returned false for M equal to m. I used this collation because codes such as 85099B have case variants and one code contains surrounding whitespace.
- I checked the largest fractional widths before writing the schema. GBP used three places and rates used four. SQL kept room for ten USD places. The loader checks widths before deleting anything.
- The first synthetic rollback test failed because Windows expanded the fixture's CSV line endings and the mock issue table used the fact width. I wrote the fixture with newline translation off and gave events 13 columns. The real CSV writer already handled Windows correctly. All 21 tests then passed.
- The first complete load took 206.285 seconds inside a 394.19 second run. Python used about 640 MiB during a fact insert sample, below its peak of about 1.05 GiB. I kept the 5,000-row batch. SQL found 436,208 affected addresses across 456,342 events. The file hash matched the earlier local result.
- I repeated the command with unchanged files. This is a harder test than loading an empty database because MySQL must delete old rows and keep enough information to undo those deletes.

- The second run took 996.27 seconds including 833.034 seconds of loading. During the long first DELETE, a read-only progress check showed 406,906 rows modified and an active transaction. I let it finish. Both snapshots matched, including 1,033,031 distinct facts and 456,342 events. The log grew to two entries. This is the evidence for idempotency.

## Phase 2 work

### Commands run from the repository root

```powershell
git status --short
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pipeline.run
git check-ignore data/processed/issues.csv data/processed/latest.log data/processed/issues.tmp
Get-FileHash data/processed/issues.csv
```

### What happened

1. The sandbox could read the repository but could not start the base Python interpreter behind the virtual environment. The Phase 1 journal described the same problem. The project commands ran with approved access to that interpreter. No reinstall was needed.
2. The reference file contains both M and m. A case-insensitive join could create two output lines for one input line. The solution was to map one reason per row, preferring the exact spelling. Both entries mean exclude from product revenue.
3. The first 11 tests passed but pandas warned about automatic type changes with fillna. Using where to keep an exact match and supply a fallback avoided that warning. Adding a revenue test brought the count to 12 passing tests.
4. The first workbook run took 141.42 seconds. Validation passed. R1 left 1,033,036 rows. Only five further rows left the dataset, all with negative prices.
5. A separate Python CSV check counted 456,342 events for 436,208 different source rows. Looking up the retained row for each duplicate explained why 19,494 raw cancellation lines became 19,104. The 390 extra copies were already gone when R2 started.
6. The same check showed every write-off had a zero price. This explains why gross transaction value equals net sales here. The filters still matter when a future workbook contains a priced inventory loss.
7. Four more checks used small temporary files for Excel addresses, missing sheets, bad headers and repeated keys. The expanded suite passed all 16 tests in 2.65 seconds.
8. Running the pipeline again took 144.23 seconds. The audit file had the same SHA-256 hash before and after. A hash is a short fingerprint of the file contents. An appended second batch would have changed it. Revenue and row counts also matched. This test covers local files only.

### What to remember

Start with the status and run ID in reports/ETL_RUN_SUMMARY.md. Then open RESULTS.md. Use the CSV to explain individual decisions. Keep that file local because it contains transaction details. The next approval is for database work.

## Phase 1 session (completed)

### Completed

- Inspected the repository and confirmed it was initialized on `main` with no commits yet.
- Verified the remote URL is `https://github.com/aarushivashisth/Retail-sales-ETL-Pipeline.git` for fetch and push.
- Verified the original workbook and all three reference CSVs exist in the requested folders.
- Read all three pages of `Data_Engineering_Assessment_Junior.pdf` using the installed `pypdf` package. It requires the two sheets `Year 2009-2010` and `Year 2010-2011`, eight cleaning rules, a MySQL model, API endpoints, and result numbers.
- Created `.venv` with Python 3.10.0 and installed pinned packages from `requirements.txt`.
- Verified imports and recorded installed versions: pandas 2.2.3, openpyxl 3.1.5, SQLAlchemy 2.0.36, PyMySQL 1.1.1, FastAPI 0.115.6, uvicorn 0.34.0, python-dotenv 1.0.1, pytest 8.3.4, and httpx 0.28.1.
- Created the initial folders, package markers, `.gitignore`, environment template, database connection helper, and read-only exploration script.
- Created the root documentation, architecture/data/testing/AI notes, and personal learning notes.
- Ran the exploration successfully across 1,067,371 rows and generated `reports/DATA_EXPLORATION.md`.
- Verified all four source files exist, confirmed the expected workbook sheet names, inspected CSV headers, and confirmed Git ignores the PDF, raw workbook, all reference CSVs, `.env`, and `.venv`.
- During initial setup, the connection check was deferred because `.env` did not yet exist.

### Commands actually executed

```powershell
git status --short --branch
git remote -v
Get-ChildItem data\raw,data\reference -File
Get-Content data\reference\country_region.csv -TotalCount 5
Get-Content data\reference\fx_rates_gbp_usd.csv -TotalCount 5
Get-Content data\reference\non_product_codes.csv -TotalCount 5
& 'C:\Users\Hp\AppData\Local\Programs\Python\Python310\python.exe' --version
& 'C:\Users\Hp\AppData\Local\Programs\Python\Python310\python.exe' -m venv .venv
& '.\.venv\Scripts\python.exe' -m pip install -r requirements.txt
& '.\.venv\Scripts\python.exe' -m pipeline.explore
& '.\.venv\Scripts\python.exe' -c "import api.database; print('api.database import: OK')"
git check-ignore -v .env .venv\Scripts\python.exe data\raw\online_retail_II.xlsx data\reference\country_region.csv data\reference\fx_rates_gbp_usd.csv data\reference\non_product_codes.csv Data_Engineering_Assessment_Junior.pdf
git remote get-url origin
```

The assessment PDF text was extracted from all three pages with `pypdf` through Python 3.10.

### Issues and resolution

- The shell's `python` command did not resolve. The Python 3.10 path was present in PATH but access to that executable was restricted in the sandbox. The already-installed Python executable was used after approval, then `.venv` was used for project commands.
- The first PDF extraction attempt hit a Windows console encoding error. Re-running with UTF-8 output succeeded and all three pages were read.
- A first shell attempt to run the virtual environment failed because the venv points to the restricted base interpreter. The approved elevated invocation is being used for execution.

### Decisions

- Pinned direct dependencies to versions known to support Python 3.10, for reproducible setup.
- Ignored both raw and reference input data because the GitHub repository is public and redistribution rights are unknown.
- Kept database credentials manual and used a generic error message to avoid printing driver details.

### Final Phase 1 verification

- The developer subsequently ran the manual MySQL check successfully and reported the following output.

  ```text
  SELECT 1 returned 1; current database is 'retail_sales_db'.
  ```

- The server responded and the selected database matched the expected name. This completed Phase 1 verification.
- The repository remains unstaged. No commit or push was performed.
