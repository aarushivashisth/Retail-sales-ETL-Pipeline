"""Apply assessment rules in order. Each step owns its input frame."""
from decimal import Decimal

import pandas as pd

from .explore import EXPECTED_COLUMNS


def deduplicate(df, audit):
    copies = df.duplicated(EXPECTED_COLUMNS)
    repeated = df.loc[df.duplicated(EXPECTED_COLUMNS, keep=False)].copy()
    repeated["kept"] = repeated.groupby(EXPECTED_COLUMNS, dropna=False, sort=False).source_id.transform("first")
    audit.record(repeated, copies.loc[repeated.index], "R1", "duplicate", "All eight fields repeat",
                 "Reject copy and retain first", "source_id", "kept", "rejection")
    return df.loc[~copies].copy()


def classify(df, audit):
    df["is_cancellation"] = df.Invoice.astype(str).str.startswith("C")
    df["is_stock_writeoff"] = df.Quantity.lt(0) & ~df.is_cancellation
    audit.record(df, df.is_cancellation, "R2", "cancellation", "C prefix", "Keep signed", "Invoice")
    audit.record(df, df.is_stock_writeoff, "R2", "write-off", "Negative units without C",
                 "Keep as inventory adjustment", "Quantity")


def customers(df, audit):
    raw = df["Customer ID"].astype("Int64")
    if raw.eq(-1).any():
        raise ValueError("Reserved customer ID -1 in source")
    df["is_placeholder_customer"] = raw.isna()
    df["customer_id"] = raw.fillna(-1).astype("int64")
    audit.record(df, raw.isna(), "R3", "missing ID", "Blank customer", "Assign placeholder",
                 "Customer ID", "customer_id", "correction")


def non_products(df, audit, codes):
    # Prefer the exact reason for M and m. Both receive the same treatment.
    lookup = {key.strip().casefold(): reason for key, reason in codes.items()}
    keys = df.StockCode.astype(str).str.strip()
    exact = keys.map(codes)
    df["non_product_reason"] = exact.where(exact.notna(), keys.str.casefold().map(lookup))
    df["is_non_product"] = df.non_product_reason.notna()
    audit.record(df, df.is_non_product, "R4", "non-product", "Listed charge or adjustment",
                 "Exclude from product revenue", "StockCode", "non_product_reason")


def prices(df, audit):
    df["unit_gbp"] = df.Price.map(lambda p: Decimal(str(p)))
    if not all(p.is_finite() for p in df.unit_gbp):
        raise ValueError("Invalid price")
    df["is_free_sample"] = df.unit_gbp.eq(0)
    negative = df.unit_gbp.lt(0)
    audit.record(df, df.is_free_sample, "R5", "zero price", "Free sample", "Keep at zero", "Price")
    audit.record(df, negative, "R5", "negative price", "Invalid price", "Reject", "Price",
                 kind="rejection")
    df.drop(index=df.index[negative], inplace=True)


def gross(df):
    df["gross_gbp"] = df.unit_gbp * df.Quantity


def convert(df, audit, rates):
    days = df.InvoiceDate.dt.normalize()
    unique = pd.DatetimeIndex(days.unique())
    positions = rates.index.get_indexer(unique, method="pad")
    if (positions < 0).any():
        raise ValueError(f"No historical FX for {unique[positions < 0].min()}")
    matches = pd.Series(rates.index.take(positions), index=unique)
    df["fx_rate_date"] = days.map(matches)
    df["fx_rate"] = df.fx_rate_date.map(rates)
    df["gross_usd"] = df.gross_gbp * df.fx_rate
    audit.record(df, df.fx_rate_date.lt(days), "R7", "fallback", "No same-day rate",
                 "Use latest prior date", "InvoiceDate", "fx_rate_date")


def geography(df, audit, countries):
    df["country_name"] = df.Country.map(countries.country_name)
    df["region"] = df.Country.map(countries.region)
    missing = df.country_name.isna() | df.region.isna()
    if missing.any():
        raise ValueError(f"Unmapped country at {df.source_id[missing].iloc[0]}")
    unknown = df.country_name.eq("Unknown")
    audit.record(df, df.Country.ne(df.country_name) & ~unknown, "R8", "renamed",
                 "Standard country name", "Map name", "Country", "country_name", "correction")
    audit.record(df, unknown, "R8", "Unknown", "Reference specifies Unknown",
                 "Retain Unknown", "Country", "country_name")


def transform(df, audit, refs):
    codes, rates, countries = refs
    if not df.source_id.is_unique or df.source_id.isna().any():
        raise ValueError("Invalid source identifiers")
    audit.rows["Raw"] = len(df)
    df = deduplicate(df, audit)
    audit.rows["R1"] = len(df)
    classify(df, audit)
    audit.rows["R2"] = len(df)
    customers(df, audit)
    audit.rows["R3"] = len(df)
    non_products(df, audit, codes)
    audit.rows["R4"] = len(df)
    prices(df, audit)
    audit.rows["R5"] = len(df)
    gross(df)
    audit.rows["R6"] = len(df)
    convert(df, audit, rates)
    audit.rows["R7"] = len(df)
    geography(df, audit, countries)
    audit.rows["R8"] = len(df)
    df["sales_eligible"] = ~df.is_stock_writeoff & ~df.is_free_sample
    df["product_eligible"] = df.sales_eligible & ~df.is_non_product
    return df
