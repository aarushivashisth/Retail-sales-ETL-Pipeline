"""Read the immutable workbook and validate small reference tables."""
from decimal import Decimal

import pandas as pd

from .explore import EXPECTED_COLUMNS, EXPECTED_SHEETS, PROJECT_ROOT

DATA = PROJECT_ROOT / "data"


def reference(folder, name, columns):
    path = folder / name
    frame = pd.read_csv(path, dtype=str, keep_default_na=False)
    if list(frame) != columns.split() or frame.empty:
        raise ValueError(f"{name} must contain rows with columns {columns}")
    if any(frame[col].str.strip().eq("").any() for col in frame):
        raise ValueError(f"Blank reference value in {name}")
    return frame.set_index(frame.columns[0], verify_integrity=True)


def references(folder=DATA / "reference"):
    codes = reference(folder, "non_product_codes.csv", "stock_code reason treatment")
    if not codes.treatment.eq("exclude").all():
        raise ValueError("Unexpected non-product treatment")
    fx = reference(folder, "fx_rates_gbp_usd.csv", "rate_date from_currency to_currency rate")
    if not (fx.from_currency.eq("GBP") & fx.to_currency.eq("USD")).all():
        raise ValueError("Expected only GBP to USD rates")
    fx.index = pd.to_datetime(fx.index, format="%Y-%m-%d")
    rates = fx.rate.map(Decimal).sort_index()
    if rates.index.hasnans or not rates.index.is_unique or any(
        not r.is_finite() or r <= 0 for r in rates
    ):
        raise ValueError("Invalid FX date or rate")
    countries = reference(folder, "country_region.csv", "country_raw country_name region")
    return codes.reason, rates, countries


def transactions(path=DATA / "raw" / "online_retail_II.xlsx"):
    sheets = []
    with pd.ExcelFile(path, engine="openpyxl") as book:
        for name in EXPECTED_SHEETS:
            if name not in book.sheet_names:
                raise ValueError(f"Missing sheet {name}")
            frame = pd.read_excel(book, sheet_name=name, keep_default_na=False,
                                  na_values=[""], dtype={"Invoice": object, "StockCode": object,
                                                         "Price": object})
            if list(frame) != EXPECTED_COLUMNS or frame.empty:
                raise ValueError(f"Expected rows and columns {EXPECTED_COLUMNS} in {name}")
            required = frame.drop(columns=["Description", "Customer ID"])
            if required.isna().any().any() or not pd.api.types.is_datetime64_any_dtype(frame.InvoiceDate):
                raise ValueError(f"Missing required field or invalid invoice date in {name}")
            del required
            if not pd.api.types.is_integer_dtype(frame.Quantity):
                raise ValueError(f"Expected integer quantities in {name}")
            frame["source_sheet"] = name
            frame["excel_row"] = range(2, len(frame) + 2)
            frame["source_id"] = name + ":" + frame.excel_row.astype(str)
            sheets.append(frame)
    return pd.concat(sheets, ignore_index=True)
