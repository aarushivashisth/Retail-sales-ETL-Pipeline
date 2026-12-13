# Architecture

## Implemented in Phase 1

`pipeline.explore` reads the original Excel workbook's two required sheets into pandas DataFrames, combines them in memory for statistics, and reads the three reference CSVs. It writes a preliminary Markdown report. It does not modify source data or load database tables.

`api.database` loads local environment variables and can create a SQLAlchemy engine for MySQL through PyMySQL. Its connection check runs `SELECT 1` and `SELECT DATABASE()` only. No schema or table creation is implemented.

## Planned architecture

```mermaid
flowchart LR
    A[Online Retail II workbook] --> B[Read both sheets]
    C[Country mapping CSV] --> D[Planned ETL]
    E[Daily GBP to USD CSV] --> D
    F[Non-product codes CSV] --> D
    B --> D
    D --> G[Raw audit copy]
    D --> H[Ordered cleaning and quality issue log]
    H --> I[MySQL star schema]
    I --> J[FastAPI]
    J --> K[Health, customer, product, KPI, quality endpoints]
```

The planned flow, schema, and API are not implemented yet.
