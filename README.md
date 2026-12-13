# Retail Sales ETL Pipeline

One command reads both Online Retail II sheets, applies R1 through R8 and replaces a validated MySQL star schema. Phase 3 covers warehouse loading. FastAPI and CI await separate approval.

## Inputs

Download the original two-sheet workbook from [Online Retail II on Kaggle](https://www.kaggle.com/datasets/mashlyn/online-retail-ii-uci). Obtain the three matching CSVs from the assessment organizer. Keep both worksheets unchanged. Put them in these local paths:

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

## MySQL connection check

Copy `.env.example` to `.env`, then fill in the local credentials yourself. The existing database must be named `retail_sales_db`. The connection check runs only `SELECT 1` and `SELECT DATABASE()`.

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env } else { Write-Host ".env already exists; leaving it unchanged." }
# Edit .env locally, then run:
.\.venv\Scripts\python.exe -m api.database
```

The `.env` file is ignored by Git. Never place credentials in source control or terminal output.

## Run the complete pipeline

On the assessment machine the empty load took 6 min 34 s. The repeat took 16 min 36 s including transactional deletes. Both committed 1,033,031 facts and 456,342 audit events. Allow extra time for a repeat, especially while the terminal shows “Clearing”.

Use MySQL 8.0.17 or newer with InnoDB, strict SQL mode and foreign keys enabled. On a fresh server, have the database administrator create the dedicated schema before the connection check.

```sql
CREATE DATABASE IF NOT EXISTS retail_sales_db CHARACTER SET utf8mb4;
```

Use a local account with CREATE, REFERENCES, SELECT, INSERT, UPDATE and DELETE rights scoped to this database. Allow disk space for the existing data, replacement rows and undo log. Keep one writer at a time. The command initializes [the seven tables](sql/schema.sql) automatically. It replaces the six warehouse and audit tables' contents on every successful run and preserves execution history.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pipeline.run
```

With the environment active, use `python -m pipeline.run`. The optional `--batch-size 5000` controls the number of rows per driver call (1 to 50,000). Workbook parsing takes several minutes before insert progress appears. Check [execution status](reports/ETL_RUN_SUMMARY.md) and [results](RESULTS.md) by run ID. The ignored files `data/processed/issues.csv` and `latest.log` are local audit details and latest attempt status.

Repeat the pipeline with unchanged inputs to compare the two latest successful SQL snapshots in [load summary](reports/DATABASE_LOAD_SUMMARY.md) and [validation](reports/DATABASE_VALIDATION.md). Open [validation queries](sql/validation_queries.sql) in MySQL Workbench with retail_sales_db selected to verify independently. See [architecture](docs/ARCHITECTURE.md), [decisions](ASSUMPTIONS.md), [tests](docs/TESTING.md) and [learning notes](learning/PIPELINE_EXPLAINED.md).
