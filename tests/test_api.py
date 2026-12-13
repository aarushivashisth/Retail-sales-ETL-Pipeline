"""Offline route tests against small synthetic tables, with no MySQL or workbook."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError
from sqlalchemy.pool import StaticPool

from api.main import app, connection


@pytest.fixture
def client():
    engine = create_engine("sqlite://", poolclass=StaticPool,
                           connect_args={"check_same_thread": False})
    with engine.begin() as db:
        db.connection.driver_connection.executescript("""
            CREATE TABLE dim_customer AS SELECT 1 customer_key, 123 customer_id, 0 is_placeholder;
            CREATE TABLE dim_country AS SELECT 1 country_key, 'France' country_name, 'Europe' region
                UNION ALL SELECT 2, 'Unknown', 'Unknown';
            CREATE TABLE dim_date AS SELECT 20101201 date_key, '2010-12' year_month_label
                UNION ALL SELECT 20110101, '2011-01';
            CREATE TABLE dim_product AS SELECT 1 product_key, 'A' stock_code, 'Alpha' canonical_description
                UNION ALL SELECT 2, 'a', 'Second';
            CREATE TABLE fact_invoice_line (customer_key, country_key, date_key, product_key,
                invoice_timestamp, source_sheet, excel_row, invoice_number, quantity,
                gross_gbp, gross_usd, sales_eligible, product_eligible);
            INSERT INTO fact_invoice_line VALUES
                (1,1,20101201,1,'2010-12-01','A',2,'I',3,8,12,1,1),
                (1,1,20101201,2,'2010-12-01','A',3,'I',1,6,9,1,1),
                (1,1,20101201,1,'2010-12-01','A',4,'C1',-1,-2,-3,1,1),
                (1,1,20101201,1,'2010-12-01','A',5,'fee',1,2,3,1,0),
                (1,1,20110101,1,'2011-01-01','A',99,'loss',-5,-9,-12,0,0),
                (1,1,20110101,1,'2011-01-01','B',9,'sample',8,0,0,0,0),
                (1,2,20110101,2,'2011-01-01','B',10,'J',2,4,6,1,1);
            CREATE TABLE data_quality_issue (rule_number, source_id);
            INSERT INTO data_quality_issue VALUES ('R1','x'), ('R2','y'), ('R3','y');
        """)
        app.dependency_overrides[connection] = lambda: db
        try:
            with TestClient(app) as test:
                yield test
        finally:
            app.dependency_overrides.clear()
    engine.dispose()


def test_health(client):
    assert client.get("/health").json() == {"status": "ok", "database": "connected"}


@pytest.mark.parametrize("error,status", [(OperationalError("", {}, Exception("private")), 503),
                                           (ValueError("private"), 500)])
def test_sanitized(client, error, status):
    def fail():
        raise error
    app.dependency_overrides[connection] = fail
    result = client.get("/health")
    assert result.status_code == status and "private" not in result.text


def test_multi_country_latest_sheet_then_numeric_row(client):
    assert client.get("/customers/123/summary").json() == {
        "customer_id": 123, "country": "Unknown", "region": "Unknown",
        "first_order_date": "2010-12-01", "last_order_date": "2011-01-01",
        "invoice_count": 4, "total_spend_gbp": "18.00", "total_spend_usd": "27.00"}


@pytest.mark.parametrize("value,status", [("44",404), ("-1",404), ("bad",422), ("0",422)])
def test_customer_errors(client, value, status):
    assert client.get(f"/customers/{value}/summary").status_code == status


@pytest.mark.parametrize("query", ["month=2010-1", "month=2010-13", "month=0000-01",
                                   "month=2010-12&limit=0", "month=2010-12&limit=-1",
                                   "month=2010-12&limit=101", "month=2010-12&limit=abc"])
def test_bad_products(client, query):
    assert client.get("/products/top?" + query).status_code == 422


def test_product_tie_and_limit(client):
    path = "/products/top?month=2010-12"
    rows = client.get(path).json()
    assert [(r["stock_code"], r["revenue_usd"]) for r in rows] == [("A","9.00"), ("a","9.00")]
    assert client.get(path + "&limit=1").json() == rows[:1]
    assert client.get("/products/top?month=2012-01").json() == []
    params = app.openapi()["paths"]["/products/top"]["get"]["parameters"]
    assert next(p for p in params if p["name"] == "limit")["schema"]["default"] == 10


def test_months(client):
    path = "/kpis/monthly?start=2010-12&end="
    december = {"month": "2010-12", "invoice_count": 3, "units_sold": 3,
                "revenue_gbp": "14.00", "revenue_usd": "21.00"}
    assert client.get(path + "2010-12").json() == [december]
    both = path + "2011-01"
    rows = client.get(both).json()
    assert [r["month"] for r in rows] == ["2010-12", "2011-01"]
    assert rows[1]["units_sold"] == 2
    assert client.get(both + "&region=Unknown").json() == rows[1:]
    assert client.get(both + "&region=Europe").json() == [december]
    for region in ["unknown", "x' OR 1=1 --"]:
        assert client.get(both + "&region=" + region).json() == []


@pytest.mark.parametrize("period", ["start=x&end=2011-01", "start=2010-12&end=2011-00",
                                    "start=2011-01&end=2010-12"])
def test_bad_period(client, period):
    assert client.get("/kpis/monthly?" + period).status_code == 422


def test_month_boundaries(client):
    for month in ("0000-12", "10000-01", "2011-00", "2011-12%0A"):
        assert client.get(f"/products/top?month={month}").status_code == 422
        assert client.get(f"/kpis/monthly?start={month}&end=9999-12").status_code == 422
        assert client.get(f"/kpis/monthly?start=0001-01&end={month}").status_code == 422
    # The exclusive upper bound is an integer key, so December 9999 is safe.
    response = client.get("/kpis/monthly?start=0001-01&end=9999-12")
    assert response.status_code == 200
    assert [row["month"] for row in response.json()] == ["2010-12", "2011-01"]
    assert client.get("/products/top?month=9999-12").json() == []


def test_customer_outside_mysql_int(client):
    assert client.get("/customers/99999999999999999999/summary").status_code == 422


def test_events(client):
    assert client.get("/data-quality/summary").json() == {
        "by_rule": {"R1":1, "R2":1, "R3":1, "R4":0, "R5":0, "R6":0, "R7":0, "R8":0},
        "total_events":3, "affected_source_rows":2}
