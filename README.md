# Retail Sales ETL Pipeline

A UK wholesaler needs reliable sales totals across two overlapping years of invoices. This project combines both Online Retail II worksheets, separates cancellations from inventory losses, and converts GBP to USD using historical rates. Each correction or rejection can be traced to a sheet and row. Five read-only FastAPI routes serve the validated MySQL snapshot.

## Architecture and repository

```text
Original workbook + three CSVs
            |
     pandas / openpyxl  -->  R1 to R8  -->  local audit CSV
                                 |
                       Python validation
                                 |
                  SQLAlchemy / PyMySQL batches
                                 |
                MySQL 8 InnoDB + SQL reconciliation
                         |                   |
                 FastAPI / Uvicorn     Markdown reports
```

| Location | Purpose |
|---|---|
| [pipeline](pipeline) | Extraction, cleaning, validation, load and reports |
| [sql](sql) | [Table definitions](sql/schema.sql) and [validation queries](sql/validation_queries.sql) |
| [api](api) | Connections, routes, SQL and Pydantic response models |
| [tests](tests) | Offline pytest suite and separate live verifier |
| [reports](reports) | [Assessment audit](reports/ASSESSMENT_COMPLIANCE.md), [submission checklist](reports/SUBMISSION_CHECKLIST.md) and run evidence |
| [docs](docs) and [learning](learning) | [Architecture](docs/ARCHITECTURE.md), [data dictionary](docs/DATA_DICTIONARY.md) and [walkthrough](learning/PIPELINE_EXPLAINED.md) |

## Setup

From the clone root use Python 3.10. PowerShell commands below assume the virtual environment is active after setup.

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q
```

If activation is blocked, replace `python` with `.\.venv\Scripts\python.exe` after creating the environment. On Linux or macOS use `python3.10 -m venv .venv` and `source .venv/bin/activate`, then the same install and test commands. Offline tests can run at this point.

## Inputs

Download the original two-sheet workbook from [Online Retail II on Kaggle](https://www.kaggle.com/datasets/mashlyn/online-retail-ii-uci). Obtain the three matching CSVs from the assessment organizer. Keep both worksheets unchanged. Put them in these local paths:

- `data/raw/online_retail_II.xlsx`
- `data/reference/country_region.csv`
- `data/reference/fx_rates_gbp_usd.csv`
- `data/reference/non_product_codes.csv`

The workbook and recruiter-provided reference files are excluded from Git because this repository is public and redistribution permission has not been established. Reviewers should place their authorized copies at the paths above. The assessment PDF is also excluded.

Create missing directories with `New-Item -ItemType Directory -Force -Path data/raw,data/reference` or `mkdir -p data/raw data/reference`. The unchanged workbook is the raw archive. Optional `python -m pipeline.explore` produces [pre-cleaning counts](reports/DATA_EXPLORATION.md).

## Prepare MySQL

Use MySQL 8.0.17 or newer with InnoDB, strict mode and foreign keys enabled. In a MySQL client create a dedicated database.

```sql
CREATE DATABASE IF NOT EXISTS retail_sales_db CHARACTER SET utf8mb4;
```

Use a local account with CREATE, REFERENCES, SELECT, INSERT, UPDATE and DELETE on this database. Copy the template once with PowerShell or use `cp -n .env.example .env` on Unix.

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Edit the ignored `.env` locally. Set DB_HOST, DB_PORT, DB_USER and DB_PASSWORD and keep DB_NAME set to `retail_sales_db`. Existing shell variables take precedence. Run `python -m api.database` to check the connection and selected database. If your server requires RSA authentication without TLS, install `python -m pip install "PyMySQL[rsa]==1.1.1"` locally.

## Run the complete ETL

**Skip this step when reviewing an already populated warehouse.** The command creates missing tables and replaces the current snapshot. Use one writer and allow space for undo logs.

```powershell
python -m pipeline.run
```

The default batch size is 5,000. The first run took about 6½ minutes and the repeat about 16½ minutes including deletes. Check the [latest attempt](reports/ETL_RUN_SUMMARY.md) against the run ID in [RESULTS.md](RESULTS.md). Detailed events and the latest log stay in ignored `data/processed/`.

Each retained invoice line in `fact_invoice_line` references customer, product, country and date dimensions. The refresh replaces these five tables and `data_quality_issue` within one transaction. A failed reconciliation rolls back the replacement. Schema setup happens separately and `etl_run_log` preserves attempts. Reports publish after commit. [Two loads](reports/DATABASE_LOAD_SUMMARY.md) matched on [all compared measures](reports/DATABASE_VALIDATION.md).

## Cleaning and business metrics

1. **R1** keeps the first exact match across eight fields. **R2** flags C invoices as cancellations and other negative quantities as write-offs.
2. **R3** groups cash under -1 and excludes it from buyer analysis. **R4** flags listed charges case-insensitively and excludes them from product revenue.
3. **R5** keeps free samples and rejects negative prices. **R6** multiplies signed quantity by GBP unit price using Decimal.
4. **R7** records the same-day or latest earlier FX rate and date. **R8** maps geography and keeps both Unknown mappings.

Net sales include signed cancellations, cash and eligible charges. Write-offs and samples are excluded. Invoices count distinct eligible identifiers. Units sum signed eligible product quantities. Rankings use unrounded product USD. Money rounds once after aggregation. See [assumptions](ASSUMPTIONS.md) for geography and tie handling.

## Verified snapshot

Of 1,067,371 lines, 34,335 duplicate copies and five negative prices were rejected. The 1,033,031 facts include 5,942 known buyers plus one placeholder. 456,342 audit events cover 436,208 source rows.

| Measure | GBP | USD |
|---|---:|---:|
| Overall net sales | 19,014,209.84 | 30,014,787.73 |
| Product-only net sales | 18,932,945.36 | 29,888,761.09 |
| December 2010 net sales | 746,723.61 | 1,169,989.72 |

## Start the local API

```powershell
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

Optionally append `--reload` for development. Open [Swagger UI](http://127.0.0.1:8000/docs) to try requests, [ReDoc](http://127.0.0.1:8000/redoc) for reference or [OpenAPI JSON](http://127.0.0.1:8000/openapi.json) for the schema. Stop with Ctrl+C. Keep this unauthenticated service local.

In another PowerShell window try these GET requests.

```powershell
curl.exe "http://127.0.0.1:8000/health"
curl.exe "http://127.0.0.1:8000/customers/12370/summary"
curl.exe "http://127.0.0.1:8000/products/top?month=2011-03&limit=5"
curl.exe "http://127.0.0.1:8000/kpis/monthly?start=2010-12&end=2010-12"
curl.exe "http://127.0.0.1:8000/kpis/monthly?start=2010-12&end=2011-01&region=Western%20Europe"
curl.exe "http://127.0.0.1:8000/data-quality/summary"
```

- Health runs SELECT 1 and returns `{"status":"ok","database":"connected"}`.
- Customers use the workbook ID. Buyer 12370 had seven invoices and USD 6821.98 in net spend.
- Products require month (YYYY-MM). Optional limit defaults to 10 and accepts 1 through 100.
- KPIs require start and end (YYYY-MM, inclusive). Omit region for all regions or supply an exact mapped name, including Unknown. December returned

```json
[{"month":"2010-12","invoice_count":1885,"units_sold":341554,"revenue_gbp":"746723.61","revenue_usd":"1169989.72"}]
```

- Quality returns by_rule, total_events and affected_source_rows. See [verified responses for all routes](reports/API_VERIFICATION.md). Money uses two-place decimal strings. Empty rankings and periods return HTTP 200 with `[]`.

Missing or reserved customers return 404 with `{"detail":"Customer not found"}`. Invalid parameters return 422, database unavailability 503 and unexpected errors 500.

On Linux or macOS replace `curl.exe` with `curl`.

## Testing and continuous integration

[GitHub Actions](.github/workflows/ci.yml) runs `python -m pytest -q` on Ubuntu with Python 3.10 for pushes and pull requests to main and manual dispatch. It installs requirements with pip caching. Synthetic files and SQLite exercise transformations, rollback and route SQL. Remote execution is pending for this revision.

Run `python -m tests.verify_api` separately with the loaded assessment database. It uses TestClient and live SQL without a running web server. CI skips this check and full ETL. Production load and MySQL crash recovery remain untested. See [testing scope](docs/TESTING.md).

## AI assistance

Codex assisted with design, implementation, tests, review and documentation. [AI usage](docs/AI_USAGE.md) describes each phase.
