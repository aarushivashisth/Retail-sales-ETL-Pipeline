# Retail Sales ETL Pipeline

A junior data engineering assessment project for exploring the Online Retail II workbook and, in later approved phases, building a repeatable ETL pipeline, MySQL model, and FastAPI service.

## Phase status

**Phase 1 is complete.** Setup and preliminary raw-data exploration are complete, and the manual MySQL check confirmed a connection to `retail_sales_db`. See [Testing](docs/TESTING.md) for the recorded output.

**Phase 2** implements extraction, ordered cleaning, audit logging, validation and local results. MySQL loading, API endpoints and CI are pending.

## Inputs

The original two-sheet Excel workbook and three assessment reference CSVs are supplied separately. Put them in these local paths:

- `data/raw/online_retail_II.xlsx`
- `data/reference/country_region.csv`
- `data/reference/fx_rates_gbp_usd.csv`
- `data/reference/non_product_codes.csv`

The workbook and recruiter-provided reference files are excluded from Git because this repository is public and redistribution permission has not been established. Reviewers should place their authorized copies at the paths above. The assessment PDF is also excluded.

## Local setup

Use Python 3.10 and PowerShell from the repository root.

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

The project environment was created with Python 3.10.0. If PowerShell does not resolve the `py` launcher, use the installed Python 3.10 executable to create `.venv`.

## Explore the source data

```powershell
.\.venv\Scripts\python.exe -m pipeline.explore
```

This reads both required sheets, inspects the reference files, and writes preliminary statistics to `reports/DATA_EXPLORATION.md`. It does not apply cleaning rules or persist modified records.

## Run Phase 2

From the repository root, run these commands after setup. With the environment active the second command is equivalent to `python -m pipeline.run`.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pipeline.run
```

The tests use synthetic data. The pipeline needs all four inputs and runs without MySQL or credentials. Allow several minutes for Excel parsing. Run one instance at a time.

Check the [latest execution](reports/ETL_RUN_SUMMARY.md) for success and match its run ID to [results](RESULTS.md), also published in [the transformation report](reports/TRANSFORMATION_RESULTS.md). See [business decisions](ASSUMPTIONS.md) for the revenue filters. Each successful run replaces local `data/processed/issues.csv`. The latest execution log is `data/processed/latest.log`. Both are ignored by Git. Keep the original workbook as the raw audit file.

## MySQL connection check

Copy `.env.example` to `.env`, then fill in the local credentials yourself. The existing database must be named `retail_sales_db`. The connection check runs only `SELECT 1` and `SELECT DATABASE()`.

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env } else { Write-Host ".env already exists; leaving it unchanged." }
# Edit .env locally, then run:
.\.venv\Scripts\python.exe -m api.database
```

The `.env` file is ignored by Git. Never place credentials in source control or terminal output.

## Later planned work

Phase 3 will design and load the MySQL tables and check repeat loads. Phase 4 will add FastAPI endpoints. Phase 5 will extend testing, CI and submission documentation. Each phase requires approval.

See [the architecture](docs/ARCHITECTURE.md), [the exploration report](reports/DATA_EXPLORATION.md), and the learning notes under `learning/`.
