"""Public JSON contracts."""
from datetime import date
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, Field, PlainSerializer

Money = Annotated[
    Decimal,
    Field(allow_inf_nan=False, description="Signed total, decimal string in currency units"),
    PlainSerializer(lambda value: format(value, ".2f"), return_type=str, when_used="json"),
]
InvoiceCount = Annotated[int, Field(description="Distinct eligible invoices including cancellations")]


class Health(BaseModel):
    status: str
    database: str


class Customer(BaseModel):
    customer_id: int = Field(description="Original workbook customer ID")
    country: str = Field(description="Mapped country of latest retained transaction")
    region: str = Field(description="Region of that same transaction")
    first_order_date: date | None = Field(description="Earliest eligible invoice date")
    last_order_date: date | None = Field(description="Latest eligible invoice date")
    invoice_count: InvoiceCount
    total_spend_gbp: Money
    total_spend_usd: Money


class Product(BaseModel):
    stock_code: str = Field(description="Exact case-sensitive stock code")
    description: str = Field(description="Canonical product name")
    revenue_usd: Money


class Monthly(BaseModel):
    month: str = Field(description="Calendar month YYYY-MM")
    invoice_count: InvoiceCount
    units_sold: int = Field(description="Net signed quantity of eligible products")
    revenue_gbp: Money
    revenue_usd: Money


class Quality(BaseModel):
    by_rule: dict[str, int] = Field(description="Event count for each cleaning rule")
    total_events: int = Field(description="All logged events including rejected records")
    affected_source_rows: int = Field(description="Distinct workbook rows with events")
