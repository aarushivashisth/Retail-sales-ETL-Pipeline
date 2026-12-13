# Architecture

The current entry point is `python -m pipeline.run`. Earlier phase sections explain how it evolved. Workbook and reference checks precede warehouse replacement. The API reads committed data independently. [CI](../.github/workflows/ci.yml) runs synthetic tests in a separate Ubuntu job with no database service or access to local files.

## Phase 4 API

Uvicorn serves api.main:app. FastAPI validates path and query inputs and runs synchronous handlers in worker threads for PyMySQL. The connection dependency uses a lazily cached SQLAlchemy engine per worker process. Pool pre-ping checks reused connections. The context manager returns each connection to the pool on success or failure.

api/queries.py binds values to fixed SELECT statements. Indexed integer date keys bound the month range. MySQL groups, sums, counts and orders results before transfer. Customer history feeds separate latest-line and eligible-total queries so joining geography cannot multiply spend. Audit counts use a separate table. api/schemas.py defines the JSON and OpenAPI contracts.

The routes issue only reads. Prefer a SELECT-only account when serving the API separately. Configuration stays in the existing local environment. Connection failures return a generic 503. Middleware masks unexpected failures with 500. No authentication is provided. Bind to loopback.

## Phase 3 warehouse

```mermaid
erDiagram
    dim_customer ||--o{ fact_invoice_line : customer_key
    dim_product ||--o{ fact_invoice_line : product_key
    dim_country ||--o{ fact_invoice_line : country_key
    dim_date ||--o{ fact_invoice_line : date_key
```

A fact represents one retained sheet row. Each dimension has one record per unique business key. Only the fact refers to all four. Rejections can exist only in data_quality_issue and the raw workbook. Use source_id for investigation. Joining events directly before summing sales can multiply a line with several events.

1. The engine from api/database.py selects the existing database. The loader checks its name, table comments and InnoDB storage. DDL runs separately because MySQL may commit it implicitly. The RUNNING log entry commits separately.
2. Extraction and R1–R8 prepare signed amounts and a temporary issue file. Python computes expected measures before any deletes. The loader checks decimal scales, builds small sorted dimensions and maps business keys to integers.
3. A single SQLAlchemy transaction deletes facts and events before dimensions. After dimension inserts, a generator produces fact tuples in schema order. The CSV reader streams issue tuples. PyMySQL uses parameterized executemany with a default of 5,000 rows per call and can split large statements. Batches limit Python memory without committing partial changes.
4. The same connection runs sql/validation_queries.sql and sees its uncommitted data. SQL performs joins, counts, exact sums and rankings. A mismatch raises an exception. SQLAlchemy rolls back the deletes and inserts together, then a separate transaction marks the attempt failed. On success the snapshot and SUCCESS update commit together.
5. The report writer reads the last two successful log entries. File replacement happens per file after commit. A file failure cannot undo a committed load. Run one process at a time, since the audit path is shared. An interrupted process may leave a RUNNING entry.

### Index choices

The customer and timestamp index supports ordered customer history. Country and date support regional periods via dim_country.region. Date and product support monthly scans. The product index supports product joins and the invoice index supports lookup across lines. The primary and unique indexes enforce identities. The event unique key starts with source_id, and a separate rule index supports counts. The log index supports recent successful snapshots. Low-selectivity flags have no standalone indexes because every insert must maintain each index.

## Phase 2 local execution

`pipeline.run` validates small CSV lookups, reads the workbook and passes a single combined DataFrame to `transform`. R1 builds a first-row lookup only for repeated groups. Later rules add columns to the surviving frame. R5 removes rejected indices. R7 looks up each distinct day once on a sorted rate index and maps the answer back. R8 maps unique country keys. Both operations preserve the line index.

`quality.Audit` streams events into an ignored temporary CSV. `validation.validate` checks stage counts and final invariants before `calculate` aggregates signed Decimal values. A successful run replaces the audit and publishes Markdown results. Each file is replaced separately. Run one process at a time and check the latest summary status and run ID before using results. A failed run can leave temporary data or earlier results. The local log and summary describe the latest attempt.

The original workbook remains the raw audit source. Phase 2 uses no database connection. Phase 3 extends this flow with MySQL.

## Implemented in Phase 1

`pipeline.explore` reads the original Excel workbook's two required sheets into pandas DataFrames, combines them in memory for statistics, and reads the three reference CSVs. It writes a preliminary Markdown report. It does not modify source data or load database tables.

`api.database` loads local environment variables and can create a SQLAlchemy engine for MySQL through PyMySQL. Its connection check runs `SELECT 1` and `SELECT DATABASE()` only. Only the pipeline calls load.initialize to create tables.

## End-to-end flow

```mermaid
flowchart LR
    A[Online Retail II workbook] --> B[Read both sheets]
    C[Country mapping CSV] --> D[Local ETL]
    E[Daily GBP to USD CSV] --> D
    F[Non-product codes CSV] --> D
    B --> D
    A --> G[Original raw audit file]
    D --> H[Ordered cleaning and quality issue log]
    H --> I[MySQL star schema]
    I --> J[FastAPI]
    J --> K[Health, customer, product, KPI, quality endpoints]
```

Phase 3 populated MySQL. Phase 4 exposes read-only analytics through FastAPI.
