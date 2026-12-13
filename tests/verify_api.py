"""Explicit integration check for the assessment snapshot. Run python -m tests.verify_api."""
import json
from time import perf_counter

from fastapi.testclient import TestClient
from sqlalchemy import text

from api.main import app, engine


def verify(client, db):
    def get(path, status=200):
        start = perf_counter()
        response = client.get(path)
        elapsed = perf_counter() - start
        assert response.status_code == status, (path, response.status_code)
        print(f"\n### GET `{path}`\n\nHTTP {status} in {elapsed:.3f} s")
        if path in ("/docs", "/redoc"):
            assert "/openapi.json" in response.text
            return
        data = response.json()
        if path == "/openapi.json":
            assert len(data["paths"]) == 5
            return
        print("\n```json\n" + json.dumps(data, indent=2) + "\n```")
        return data

    assert db.scalar(text("SELECT DATABASE()")) == "retail_sales_db"
    assert get("/health") == {"status":"ok", "database":"connected"}
    for path in ["/docs", "/redoc", "/openapi.json"]:
        get(path)

    buyer = get("/customers/12370/summary")
    key = db.scalar(text("SELECT customer_key FROM dim_customer WHERE customer_id=12370"))
    countries = db.execute(text("""
        SELECT country_name, region FROM fact_invoice_line JOIN dim_country USING(country_key)
        WHERE customer_key=:k ORDER BY invoice_timestamp, source_sheet, excel_row
    """), {"k":key}).all()
    assert len(set(countries)) > 1
    assert countries[-1] == (buyer["country"], buyer["region"])
    totals = db.execute(text("""
        SELECT MIN(calendar_date), MAX(calendar_date), COUNT(DISTINCT invoice_number),
               ROUND(SUM(quantity*unit_gbp),2), ROUND(SUM(quantity*unit_gbp*fx_rate),2)
        FROM fact_invoice_line JOIN dim_date USING(date_key)
        WHERE customer_key=:k AND NOT is_stock_writeoff AND unit_gbp>0
    """), {"k":key}).one()
    assert buyer["customer_id"] == 12370
    assert list(map(str, totals)) == [str(buyer[k]) for k in (
        "first_order_date","last_order_date","invoice_count","total_spend_gbp","total_spend_usd")]
    print("\nIndependent totals and latest geography matched across", sorted(set(countries)))

    products = get("/products/top?month=2011-03&limit=5")
    assert [(p["stock_code"],p["revenue_usd"]) for p in products] == [
        ("22423","27178.96"), ("85099B","16316.73"), ("47566","14675.35"),
        ("85099F","9431.88"), ("85123A","8958.84")]

    base = "/kpis/monthly?start=2010-12&end="
    dec = get(base + "2010-12")
    assert (dec[0]["revenue_gbp"],dec[0]["revenue_usd"]) == ("746723.61","1169989.72")
    for region in (None, "Western Europe"):
        rows = get(base + "2011-01" + ("&region=Western%20Europe" if region else ""))
        expected = db.execute(text("""
            SELECT DATE_FORMAT(invoice_timestamp,'%Y-%m'), COUNT(DISTINCT invoice_number),
                   SUM(IF(is_non_product,0,quantity)), ROUND(SUM(quantity*unit_gbp),2),
                   ROUND(SUM(quantity*unit_gbp*fx_rate),2)
            FROM fact_invoice_line
            WHERE invoice_timestamp >= '2010-12-01' AND invoice_timestamp < '2011-02-01'
              AND NOT is_stock_writeoff AND unit_gbp>0
              AND (:r IS NULL OR country_key IN (SELECT country_key FROM dim_country WHERE region=:r))
            GROUP BY 1 ORDER BY 1
        """), {"r":region}).all()
        assert len(rows) == len(expected) == 2
        for row, values in zip(rows, expected):
            assert list(map(str, values)) == [str(row[k]) for k in (
                "month","invoice_count","units_sold","revenue_gbp","revenue_usd")]
        if not region:
            assert rows[:1] == dec
        print("\nBoth months matched independent SQL on all five fields.")

    quality = get("/data-quality/summary")
    assert quality == {"by_rule": dict(zip(
        ["R1","R2","R3","R4","R5","R6","R7","R8"],
        [34335,22497,235151,5674,6019,0,133419,19247])),
        "total_events":456342, "affected_source_rows":436208}
    for value in ("99999999","-1"):
        get(f"/customers/{value}/summary", 404)
    for path in ("/products/top?month=2011-13", "/products/top?month=2011-03&limit=0",
                 base + "2010-11", "/customers/bad/summary"):
        get(path, 422)
    assert get("/products/top?month=2026-01") == []
    assert get(base + "2010-12&region=NoMatch") == []
    print("\nAll snapshot comparisons and status checks passed.")


if __name__ == "__main__":
    try:
        with TestClient(app) as client, engine().connect() as db:
            verify(client, db)
    except Exception as error:
        raise SystemExit(f"Verification failed ({type(error).__name__})") from None
