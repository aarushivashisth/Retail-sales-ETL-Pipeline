"""Synchronous FastAPI routes over the existing MySQL snapshot."""
from functools import lru_cache
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Path, Query
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.engine import Connection
from sqlalchemy.exc import InterfaceError, OperationalError, TimeoutError

from api import queries, schemas
from api.database import create_database_engine

app = FastAPI(
    title="Retail Sales API",
    description="Read-only invoice analytics and cleaning history from MySQL.",
    version="1.0.0",
    responses={503: {"description": "Database unavailable"}, 500: {"description": "Internal error"}},
)
engine = lru_cache(maxsize=1)(create_database_engine)


def connection():
    try:
        db = engine().connect()
    except Exception:
        raise HTTPException(503, "Database unavailable") from None
    with db:
        yield db


DB = Annotated[Connection, Depends(connection)]
MONTH = r"^[0-9]{4}-(0[1-9]|1[0-2])$"


@app.exception_handler(OperationalError)
@app.exception_handler(InterfaceError)
@app.exception_handler(TimeoutError)
async def unavailable(request, error):
    return JSONResponse({"detail": "Database unavailable"}, status_code=503)


@app.middleware("http")
async def sanitize_errors(request, call_next):
    try:
        return await call_next(request)
    except Exception:
        return JSONResponse({"detail": "Internal server error"}, status_code=500)


def boundary(month: str, following: bool = False) -> int:
    """Return the first date key of this or the next calendar month."""
    year, number = map(int, month.split("-"))
    if year == 0:
        raise HTTPException(422, "Year must be positive")
    if following:
        year, offset = divmod(year * 12 + number, 12)
        number = offset + 1
    return year * 10000 + number * 100 + 1


@app.get("/health", tags=["Service"], summary="Check API and MySQL availability")
def health(db: DB) -> schemas.Health:
    if db.execute(text("SELECT 1")).scalar_one() != 1:
        raise HTTPException(503, "Database unavailable")
    return schemas.Health(status="ok", database="connected")


@app.get("/customers/{customer_id}/summary", tags=["Sales"], summary="Summarize a known buyer",
         responses={404: {"description": "Unknown or reserved customer"}})
def customer(db: DB, customer_id: Annotated[int, Path(le=2147483647, description="Workbook customer ID")]) -> schemas.Customer:
    if customer_id != -1 and customer_id <= 0:
        raise HTTPException(422, "Expected a positive customer ID")
    if customer_id != -1:
        row = db.execute(queries.CUSTOMER, {"customer_id": customer_id}).mappings().first()
        if row:
            return schemas.Customer(**row)
    raise HTTPException(404, "Customer not found")


@app.get("/products/top", tags=["Sales"], summary="Rank products by net USD revenue")
def products(db: DB, month: Annotated[str, Query(pattern=MONTH, description="Sales month YYYY-MM")],
             limit: Annotated[int, Query(ge=1, le=100, description="Maximum products")] = 10
             ) -> list[schemas.Product]:
    params = {"lo": boundary(month), "hi": boundary(month, True), "limit": limit}
    return db.execute(queries.PRODUCTS, params).mappings().all()


@app.get("/kpis/monthly", tags=["Sales"], summary="Show monthly net sales and product units")
def monthly(db: DB, start: Annotated[str, Query(pattern=MONTH, description="First month YYYY-MM")],
            end: Annotated[str, Query(pattern=MONTH, description="Last month YYYY-MM inclusive")],
            region: Annotated[str | None, Query(max_length=100, description="Exact mapped region")] = None
            ) -> list[schemas.Monthly]:
    if start > end:
        raise HTTPException(422, "Start must not follow end")
    params = {"lo": boundary(start), "hi": boundary(end, True), "region": region}
    return db.execute(queries.MONTHLY, params).mappings().all()


@app.get("/data-quality/summary", tags=["Quality"], summary="Count cleaning events and affected rows")
def quality(db: DB) -> schemas.Quality:
    counts = {f"R{i}": 0 for i in range(1, 9)}
    counts.update(db.execute(queries.RULES).all())
    return schemas.Quality(by_rule=counts, **db.execute(queries.QUALITY).mappings().one())
