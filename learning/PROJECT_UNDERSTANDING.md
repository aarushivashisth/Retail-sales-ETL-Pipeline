# Understanding the Retail Pipeline

## Final reading order

Start with `pipeline/run.py` and follow the calls in the code maps below. Then read `api/main.py` alongside the SQL and expected responses. These files connect the pieces.

| File | What goes in and what comes out |
|---|---|
| requirements.txt | pip reads package constraints. Pydantic v2 provides PlainSerializer for fixed decimal strings. |
| .env.example and .gitignore | Copy the template locally. api/database.py loads settings with dotenv and creates a SQLAlchemy URL. Git ignores local secrets and generated files. |
| tests/test_api.py | The pytest client fixture builds SQLite data using SQLAlchemy, replaces the FastAPI connection and sends TestClient requests. Assertions check SQL results, errors, limits and extreme months. |
| tests/verify_api.py | verify sends requests with the real connection and compares JSON to MySQL queries and known figures. It prints checks and fails on disagreement. It is an explicit integration command. |
| .github/workflows/ci.yml | GitHub reads the YAML triggers, checks out a revision, prepares Python and pip caching, installs requirements and reports pytest's exit status. |
| reports/DATA_EXPLORATION.md and reports/TRANSFORMATION_RESULTS.md | Compare input counts with ordered rule counts to explain what changed. |
| reports/ETL_RUN_SUMMARY.md and RESULTS.md | Compare the latest attempt ID with the successful results before quoting numbers. |
| reports/API_VERIFICATION.md | Historical live requests for one identified snapshot. A new ETL run cannot refresh this evidence. |
| reports/ASSESSMENT_COMPLIANCE.md and reports/SUBMISSION_CHECKLIST.md | Trace each assessment item to code, then check publication and remote CI separately. |
| docs/ARCHITECTURE.md and docs/DATA_DICTIONARY.md | Explain the flow between modules and the meaning of stored fields. |
| docs/TESTING.md and docs/AI_USAGE.md | Separate testing evidence by environment and describe assisted work. |

The other learning notes explain the flow, record development decisions and provide interview practice. The phase headings show when each piece was introduced.

## Phase 4 API

- Uvicorn is the web server. It listens on port 8000 and hands HTTP requests to the app in api/main.py. FastAPI connects URLs to Python functions. It fits this project because type hints support validation and automatic documentation.
- connection() asks the cached SQLAlchemy engine for a connection. PyMySQL speaks to MySQL. A pool keeps connections available for reuse. The with block releases the borrowed connection even after an error.
- boundary() turns December 2010 into 20101201 or, for the next boundary, 20110101. This includes the whole last day. FastAPI checks the month pattern and limit before calling the route. monthly() also checks the order of dates.
- api/queries.py holds SQL. A placeholder such as `:region` receives a value separately. The driver treats quotes in the supplied name as data. This prevents a user from adding SQL commands through the filter.
- Pydantic checks the response fields in api/schemas.py. Money keeps decimal precision and becomes a string such as "746723.61". A date appears as year-month-day.
- FastAPI publishes a machine-readable description at /openapi.json. Swagger UI reads it at /docs. Open a route, choose Try it out, enter parameters and select Execute to inspect the response. ReDoc shows the same contract in reference form.

## Phase 3 code map

Follow a line from the workbook through the files below.

| File | What to look for |
|---|---|
| sql/schema.sql | Creates tables if missing. The fact needs four matching parents. Each audit event only needs a source address because a rejected line has no fact. |
| pipeline/run.py | main starts a log entry, runs the rules, calls calculate for Python totals, starts the refresh and publishes the reports. metrics gives the same human-readable totals to the original tests. |
| pipeline/load.py | initialize checks the database and table ownership. start_run saves the attempt. descriptions counts names and keeps the first alphabetical winner. dimensions builds four small lists. facts uses dictionaries to find keys and yields one tuple at a time. insert_batches takes a group of tuples. refresh controls the transaction. finish updates the log. |
| sql/validation_queries.sql | COUNT checks sizes. LEFT JOIN keeps facts visible even if a parent is missing. SUM adds eligible signed money. GROUP BY combines rows for the same rule or stock code. ORDER BY ranks exact amounts before LIMIT takes five. |
| pipeline/database_validation.py | reconcile runs those SQL queries. check raises Mismatch if a result differs from Python. It returns a small snapshot containing counts, totals and rankings. |
| pipeline/database_reports.py | database_reports reads two successful snapshots and makes the comparison table. The report uses the values saved in MySQL. |
| tests/test_load.py | Small examples check names, dates, keys, money and a failure after inserts. The rollback test and API tests use in-memory SQLite. |

Start with reports/DATABASE_LOAD_SUMMARY.md to see how long inserts and deletes took. Look at reports/DATABASE_VALIDATION.md for the two columns of evidence. Compare the same measure across runs. A changing run ID is expected. A changing source count with the same file needs investigation.

## Phase 2 code map

Start with `pipeline/run.py`. Each module has one main job.

| File | Functions to explain |
|---|---|
| extract.py | `reference` checks one CSV and its unique key. `references` prepares three lookups and checks currencies and rates. `transactions` reads the two sheets and adds row addresses before combining them. |
| transform.py | `transform` calls the eight functions explained in PIPELINE_EXPLAINED.md. It records the size after every step and adds the two revenue flags. |
| quality.py | `Audit` writes the header once. `record` selects affected rows and writes one CSV line per event. `rejected` adds duplicate copies and negative prices. |
| validation.py | `validate` checks the cleaned data and counts. It raises an error if a condition fails, so no new totals are published for invalid data. |
| run.py | `main` controls order and timing. `calculate` filters dates and adds money. `metrics` returns its Markdown portion. `money` formats the final sum. `stages` builds the count table. `publish` writes a temporary file before replacing a report. |
| tests/test_pipeline.py | `execute` creates tiny input tables, runs the rules and checks validation. Each test changes a few fields to isolate a question. |

Python's csv writer saves each event as it happens. Counter stores only a total for each rule and issue pair. Decimal handles money. uuid4 gives a run its own ID. datetime gives UTC times and perf_counter measures elapsed seconds. pathlib builds paths from the project folder. pytest runs tests, and StringIO acts like a small file in memory.

A pandas DataFrame is a table. A Series is one column. A mask is a list of true or false answers aligned to row labels. For example, `df.Quantity.lt(0)` finds negative units. `&` requires both conditions and `~` reverses a condition. Using `loc` with a mask selects the right rows even after some labels have been removed. A groupby combines rows with the same key for a calculation.

## Phase 1 snapshot

These foundations are still used in the final version.

## Project folders and files

- `data/raw/` is the local home for the original workbook. Git ignores the workbook.
- `data/reference/` holds the three local reference CSVs. They are also excluded from Git because redistribution permission is not known.
- `data/processed/` holds generated outputs and is ignored by Git.
- `pipeline/__init__.py` marks the exploration code as a Python package.
- `pipeline/explore.py` reads the workbook and reference files and creates the preliminary statistics report.
- `api/__init__.py` marks API support code as a package.
- `api/database.py` builds a SQLAlchemy engine from `.env` and provides a read-only database connection check.
- `sql/` contains schema and reconciliation SQL.
- `tests/__init__.py` marks the tests folder as a package. It also allows python -m tests.verify_api.
- `reports/DATA_EXPLORATION.md` contains measured raw-data statistics from the local inputs.
- `docs/` holds architecture, data, and verification documentation.
- `learning/` contains interview and project learning notes.
- `.gitignore` excludes local credentials, Python caches, the virtual environment, recruiter inputs, generated datasets, and logs.
- `.env.example` shows the required database variable names without credentials.
- `.env` is a local file the student creates and edits. It is not tracked.
- `requirements.txt` pins the direct Python dependencies used by the project.
- `README.md`, `ASSUMPTIONS.md`, `RESULTS.md`, and `AGENTS.md` explain use, decisions, result status, and future working rules.

## Exploration functions

`explore(workbook_path, reference_dir, output_path)` is the main exploration function. It checks that the workbook is an Excel file and that both assessment sheets and their eight original columns are present. It reads the sheets, combines them in memory, reads the CSVs, calculates counts and ranges, and writes Markdown. It does not perform the assessment cleaning.

`_find_column(frame, name)` locates a CSV column without being sensitive to upper/lower case.

`_duplicate_summary(frame, key)` reports repeated reference keys and keys whose other values conflict.

`_csv_info(path)` reads one reference CSV and returns its rows, columns, and row count.

`main()` parses optional file paths and makes the module executable with `python -m pipeline.explore`.

## Pandas operations

- `pd.ExcelFile` inspects the workbook's real sheet names.
- `pd.read_excel` reads each required sheet.
- `pd.concat` stacks both sheets for combined exploration.
- `isna().sum()` counts missing values without filling them.
- `duplicated()` counts repeated full rows for the preliminary duplicate check.
- `to_datetime(..., errors="coerce")` parses dates and makes invalid values countable.
- `to_numeric(..., errors="coerce")` lets the report count invalid numeric values safely.
- String case-folding allows the non-product check to match `post` and `POST`.
- `nunique()` counts distinct codes and non-null customers.

## Libraries and virtual environments

- **pandas** reads tabular data and calculates the exploration statistics.
- **openpyxl** is the Excel engine pandas uses for `.xlsx` files.
- **SQLAlchemy** creates a structured MySQL URL and engine.
- **PyMySQL** speaks the MySQL protocol from Python.
- **python-dotenv** reads the local `.env` file into environment variables.
- **FastAPI** and **Uvicorn** serve the five Phase 4 endpoints.
- **pytest** and **httpx** support the automated suite and TestClient requests.

`.venv` is a private Python installation for this project. It keeps these project libraries separate from other Python work on the computer. Run its Python executable directly in PowerShell with `\.venv\Scripts\python.exe`.

## Environment variables and database connection

`.env.example` contains `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, and `DB_PASSWORD`. The student copies it to `.env` and manually adds credentials. The `.env` file is ignored by Git.

`create_database_engine()` checks the required settings and uses SQLAlchemy `URL.create()`. This safely handles special characters in credentials. The password is passed into the connection URL and never printed by the helper.

SQLAlchemy is a Python database toolkit. It manages a connection engine. PyMySQL is the driver that communicates with MySQL. `test_database_connection()` connects and runs `SELECT 1` plus `SELECT DATABASE()`. These statements only read connection state and do not create tables.

Run the check after manually configuring `.env` with:

```powershell
.\.venv\Scripts\python.exe -m api.database
```

## Important choices

- The source workbook remains untouched. Exploration reads it and reports statistics separately.
- Both sheets must be present with the assessment's exact names and column order. If either is missing, exploration stops with an error.
- Duplicate counts describe extra copies beyond the first one. R1 confirmed 34,335 copies.
- Historical FX coverage means an invoice date has an exact rate or a rate earlier than it. The exploration phase does not convert amounts.
- Local recruiter inputs are ignored by Git because the GitHub repository is public and redistribution permission is unconfirmed.
- See RESULTS.md for verified ETL and API figures.
