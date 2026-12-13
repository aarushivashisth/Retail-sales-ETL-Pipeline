"""Transactional MySQL refresh for the fixed historical workbook."""
import csv
import json
from datetime import datetime, timezone
from itertools import islice
from time import perf_counter

import pandas as pd
from sqlalchemy import text

from .extract import PROJECT_ROOT
from .database_validation import reconcile

SQL = PROJECT_ROOT / "sql"
DIMENSIONS = ("dim_customer", "dim_product", "dim_country", "dim_date")
TABLES = ("fact_invoice_line", "data_quality_issue", *DIMENSIONS)


def initialize(engine):
    """Refuse name collisions before executing any DDL."""
    with engine.begin() as conn:
        if conn.exec_driver_sql("SELECT DATABASE()").scalar_one() != "retail_sales_db":
            raise RuntimeError("Unexpected database")
        existing = conn.exec_driver_sql("""
            SELECT table_name, engine, table_comment FROM information_schema.tables
            WHERE table_schema=DATABASE()""")
        for table, storage, marker in existing:
            if table.lower() in (*TABLES, "etl_run_log") and (
                storage != "InnoDB" or marker != "retail_sales_etl_v1"
            ):
                raise RuntimeError("Unexpected table ownership or storage")
        for statement in (SQL / "schema.sql").read_text(encoding="utf-8").split(";"):
            if statement.strip():
                conn.exec_driver_sql(statement)


def descriptions(codes, values):
    names = values.fillna("").astype(str).str.strip()
    counts = names.groupby([codes, names], sort=True).size()
    # Sorted groups give alphabetical priority when frequencies tie.
    best = {}
    for (code, name), count in counts.items():
        if name and count > best.get(code, (0, ""))[0]:
            best[code] = count, name
    return {code: pair[1] for code, pair in best.items()}


def dimensions(df):
    codes = df.StockCode.astype(str)
    names = descriptions(codes, df.Description)
    products = df.loc[~codes.duplicated(), ["is_non_product", "non_product_reason"]].copy()
    products.index = codes[~codes.duplicated()]
    countries = df.drop_duplicates("Country").sort_values("Country")
    days = pd.date_range(df.InvoiceDate.min().date(), df.InvoiceDate.max().date())
    return {
        "dim_customer": [(i, int(cid), bool(cid == -1))
                         for i, cid in enumerate(sorted(set(df.customer_id) | {-1}), 1)],
        "dim_product": [(i, code, names.get(code, "[No description]"), bool(flag),
                         reason if flag else None)
                        for i, (code, flag, reason) in enumerate(
                            products.sort_index().itertuples(name=None), 1)],
        "dim_country": [(i, r.Country, r.country_name, r.region)
                        for i, r in enumerate(countries.itertuples(), 1)],
        "dim_date": [(int(d.strftime("%Y%m%d")), d.date(), d.day, d.month, d.month_name(),
                      d.quarter, d.year, d.strftime("%Y-%m"), d.isoweekday(), d.weekday() >= 5)
                     for d in days],
    }


def facts(df, dims):
    customer, product, country, calendar = [
        {row[1]: row[0] for row in dims[table]} for table in DIMENSIONS
    ]
    for i, r in enumerate(df.itertuples(index=False), 1):
        stamp = r.InvoiceDate.to_pydatetime()
        yield (i, r.source_id, r.source_sheet, r.excel_row, str(r.Invoice),
               customer[r.customer_id], product[str(r.StockCode)], country[r.Country],
               calendar[stamp.date()], stamp, None if pd.isna(r.Description) else str(r.Description),
               r.Quantity, r.unit_gbp, r.gross_gbp, r.fx_rate, r.fx_rate_date.date(), r.gross_usd,
               r.is_cancellation, r.is_stock_writeoff, r.is_placeholder_customer,
               r.is_non_product, r.is_free_sample, r.sales_eligible, r.product_eligible)


def insert_batches(conn, table, rows, size):
    """Use schema column order. PyMySQL combines parameter tuples into multi-row INSERTs."""
    iterator = iter(rows)
    total = 0
    while batch := list(islice(iterator, size)):
        placeholders = ",".join(["%s"] * len(batch[0]))
        conn.exec_driver_sql(f"INSERT INTO {table} VALUES ({placeholders})", batch)
        total += len(batch)
        if total % 100000 < len(batch):
            print(table, total, flush=True)
    print(table, total, "loaded", flush=True)


def start_run(engine, run_id, started):
    with engine.begin() as conn:
        conn.execute(text("""INSERT INTO etl_run_log (run_id,started_at,status)
                             VALUES (:id,:started,'RUNNING')"""),
                     {"id": run_id, "started": started.replace(tzinfo=None)})


def finish(conn, run_id, clock, audit, load_time=None, snapshot=None, error=None):
    values = dict(id=run_id, ended=datetime.now(timezone.utc).replace(tzinfo=None),
                  duration=round(perf_counter() - clock, 3), load=load_time,
                  status="FAILED" if error else "SUCCESS", error=error,
                  raw=audit.rows.get("Raw"), duplicates=audit.counts["R1", "duplicate"],
                  rejected=audit.rejected, facts=audit.rows.get("R8"),
                  events=sum(audit.counts.values()), result=json.dumps(snapshot) if snapshot else None)
    conn.execute(text("""
        UPDATE etl_run_log SET ended_at=:ended, duration_seconds=:duration, load_seconds=:load,
        status=:status, raw_count=:raw, duplicate_count=:duplicates, rejected_count=:rejected,
        fact_count=:facts, event_count=:events, error_summary=:error, validation_json=:result
        WHERE run_id=:id AND status='RUNNING'"""), values)


def refresh(engine, df, audit, path, run_id, clock, size, expected):
    if not 1 <= size <= 50000:
        raise ValueError("Invalid batch size")
    start = perf_counter()
    for col, scale in {"unit_gbp": 4, "gross_gbp": 4, "fx_rate": 6, "gross_usd": 10}.items():
        if any(value.as_tuple().exponent < -scale for value in df[col]):
            raise ValueError(f"Excess scale in {col}")
    dims = dimensions(df)
    with engine.begin() as conn:
        mode, checks = conn.exec_driver_sql("SELECT @@sql_mode, @@foreign_key_checks").one()
        if "STRICT_" not in mode or not checks:
            raise RuntimeError("Strict mode and foreign keys required")
        for table in TABLES:
            print("Clearing", table, flush=True)
            conn.exec_driver_sql(f"DELETE FROM {table}")
        for table, rows in dims.items():
            insert_batches(conn, table, rows, size)
        insert_batches(conn, "fact_invoice_line", facts(df, dims), size)
        with path.open(encoding="utf-8", newline="") as stream:
            reader = csv.reader(stream)
            next(reader)
            events = ((i, *row) for i, row in enumerate(reader, 1))
            insert_batches(conn, "data_quality_issue", events, size)
        elapsed = round(perf_counter() - start, 3)
        print("Reconciling MySQL aggregates", flush=True)
        snapshot = reconcile(conn, df, dims, audit, expected)
        finish(conn, run_id, clock, audit, elapsed, snapshot)
    print("Warehouse committed", flush=True)
