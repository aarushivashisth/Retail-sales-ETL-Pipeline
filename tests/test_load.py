from datetime import datetime
from decimal import Decimal

import pytest
from sqlalchemy import create_engine

from pipeline import load
from tests.test_pipeline import execute


def test_product_identity_and_names():
    df, _, _ = execute({"StockCode": "M", "Description": " Zoo "},
                       {"StockCode": "M", "Description": "Alpha"},
                       {"StockCode": "m", "Description": None},
                       {"StockCode": "m ", "Description": "  "})
    products = load.dimensions(df)["dim_product"]
    assert [(p[1], p[2]) for p in products] == [
        ("M", "Alpha"), ("m", "[No description]"), ("m ", "[No description]")]


def test_mode_and_calendar():
    df, _, _ = execute({"Description": "A"}, {"Description": "B"},
                       {"Description": " B ", "InvoiceDate": datetime(2011, 3, 7)})
    dims = load.dimensions(df)
    assert dims["dim_product"][0][2] == "B"
    assert [r[-1] for r in dims["dim_date"]] == [False, True, True, False]


def test_keys_and_money():
    df, _, _ = execute({}, {"Customer ID": None, "Country": "Unspecified"})
    dims = load.dimensions(df)
    assert dims["dim_customer"] == [(1, -1, True), (2, 123, False)]
    known, cash = load.facts(df, dims)
    assert known[5:9] == (2, 1, 1, 20110304)
    assert cash[5:9] == (1, 1, 2, 20110304)
    assert known[16] == Decimal("0.45")
    assert all(isinstance(known[i], Decimal) for i in [12, 13, 14, 16])


def test_scale_guard():
    df, audit, _ = execute({"Price": "0.00001"})
    with pytest.raises(ValueError, match="scale"):
        load.refresh(None, df, audit, None, "", 0, 10, None)


def test_refresh_rollback(tmp_path, monkeypatch):
    # SQLite holds synthetic rows only. Adapt MySQL syntax at the connection boundary.
    from sqlalchemy import event
    engine = create_engine("sqlite://")
    df, audit, log = execute({})
    path = tmp_path / "audit.csv"
    path.write_text(log, encoding="utf-8", newline="")
    dims = load.dimensions(df)
    with engine.begin() as conn:
        for table in load.TABLES:
            width = len(dims[table][0]) if table in dims else 24
            if table == "data_quality_issue":
                width = 13
            columns = ",".join(f"c{i}" for i in range(width))
            conn.exec_driver_sql(f"CREATE TABLE {table} ({columns})")
            conn.exec_driver_sql(f"INSERT INTO {table}(c0) VALUES (999)")

    @event.listens_for(engine, "before_cursor_execute", retval=True)
    def translate(conn, cursor, sql, params, context, many):
        if "@@sql_mode" in sql:
            return "SELECT 'STRICT_TRANS_TABLES', 1", ()
        if many:
            params = [tuple(map(str, row)) for row in params]
        elif params:
            params = tuple(map(str, params))
        return sql.replace("%s", "?"), params

    def fail(*args):
        raise ValueError("forced failure")

    monkeypatch.setattr(load, "reconcile", fail)
    with pytest.raises(ValueError, match="forced failure"):
        load.refresh(engine, df, audit, path, "", 0, 2, None)
    with engine.connect() as conn:
        for table in load.TABLES:
            assert conn.exec_driver_sql(f"SELECT c0 FROM {table}").all() == [(999,)]
