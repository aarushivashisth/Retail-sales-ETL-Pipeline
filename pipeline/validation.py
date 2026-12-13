"""Fail before publishing results if any invariant breaks."""
from decimal import Decimal

from .explore import EXPECTED_COLUMNS


def validate(df, audit):
    expected = audit.rows["Raw"] - audit.counts["R1", "duplicate"]
    for rule in range(1, 9):
        if rule == 5:
            expected -= audit.counts["R5", "negative price"]
        if audit.rows[f"R{rule}"] != expected:
            raise ValueError(f"Row reconciliation failed at R{rule}")
    if len(df) != expected or not df.source_id.is_unique or df.source_id.isna().any():
        raise ValueError("Final row count or identity failure")
    if df.duplicated(EXPECTED_COLUMNS).any():
        raise ValueError("Exact duplicates remain")
    if (df.is_cancellation & df.is_stock_writeoff).any():
        raise ValueError("Overlapping R2 flags")
    if df[["customer_id", "country_name", "region", "fx_rate_date"]].isna().any().any():
        raise ValueError("Missing customer, geography or FX date")
    if df.fx_rate_date.gt(df.InvoiceDate.dt.normalize()).any():
        raise ValueError("Future FX date")
    for col in ["unit_gbp", "gross_gbp", "fx_rate", "gross_usd"]:
        if not all(isinstance(x, Decimal) and x.is_finite() for x in df[col]):
            raise ValueError(f"Invalid Decimal in {col}")
    if df.unit_gbp.lt(0).any() or df.fx_rate.le(0).any():
        raise ValueError("Negative price or nonpositive rate")
