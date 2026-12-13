# Retail Sales ETL Pipeline

A junior data engineering assessment project for exploring the Online Retail II workbook and, in later approved phases, building a repeatable ETL pipeline, MySQL model, and FastAPI service.

## Phase status

**Phase 1 is complete.** Setup and preliminary raw-data exploration are complete, and the manual MySQL check confirmed a connection to `retail_sales_db`. See [Testing](docs/TESTING.md) for the recorded output.

Phase 2 has not started. The ETL cleaning and load, MySQL tables, API endpoints, automated tests, execution logging, and CI remain planned work. No assessment results have been calculated from an executed ETL pipeline yet.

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

## MySQL connection check

Copy `.env.example` to `.env`, then fill in the local credentials yourself. The existing database must be named `retail_sales_db`. The connection check runs only `SELECT 1` and `SELECT DATABASE()`.

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env } else { Write-Host ".env already exists; leaving it unchanged." }
# Edit .env locally, then run:
.\.venv\Scripts\python.exe -m api.database
```

The `.env` file is ignored by Git. Never place credentials in source control or terminal output.

## Later planned work

Phase 2 will implement the assessment cleaning rules. Phase 3 will design and load the MySQL tables. Phase 4 will add the requested FastAPI endpoints. Phase 5 will complete tests, logging, validation, CI, results, and submission documentation. Work on these phases requires approval before implementation.

See [the architecture](docs/ARCHITECTURE.md), [the exploration report](reports/DATA_EXPLORATION.md), and the learning notes under `learning/`.
