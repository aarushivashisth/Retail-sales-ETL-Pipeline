# Architecture

## Phase 2 local execution

`pipeline.run` validates small CSV lookups, reads the workbook and passes a single combined DataFrame to `transform`. R1 builds a first-row lookup only for repeated groups. Later rules add columns to the surviving frame. R5 removes rejected indices. R7 looks up each distinct day once on a sorted rate index and maps the answer back. R8 maps unique country keys. Both operations preserve the line index.

`quality.Audit` streams events into an ignored temporary CSV. `validation.validate` checks stage counts and final invariants before `metrics` aggregates signed Decimal values. A successful run replaces the audit and publishes Markdown results. Each file is replaced separately. Run one process at a time and check the latest summary status and run ID before using results. A failed run can leave temporary data or earlier results. The local log and summary describe the latest attempt.

The original workbook remains the raw audit source. Phase 2 uses no database connection. Database loading and API queries are future work.

## Implemented in Phase 1

`pipeline.explore` reads the original Excel workbook's two required sheets into pandas DataFrames, combines them in memory for statistics, and reads the three reference CSVs. It writes a preliminary Markdown report. It does not modify source data or load database tables.

`api.database` loads local environment variables and can create a SQLAlchemy engine for MySQL through PyMySQL. Its connection check runs `SELECT 1` and `SELECT DATABASE()` only. No schema or table creation is implemented.

## Planned architecture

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

The local pipeline ends with validated lines, an audit file and reports. The diagram shows the proposed database and API extension.
