"""Read-only preliminary exploration of the provided retail source files."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXPECTED_SHEETS = ["Year 2009-2010", "Year 2010-2011"]
EXPECTED_COLUMNS = [
    "Invoice", "StockCode", "Description", "Quantity", "InvoiceDate",
    "Price", "Customer ID", "Country",
]


def _find_column(frame: pd.DataFrame, name: str) -> str:
    """Find a reference column without depending on letter case."""
    for column in frame.columns:
        if str(column).strip().casefold() == name.casefold():
            return column
    raise ValueError(f"Required column {name!r} was not found in {list(frame.columns)!r}")


def _duplicate_summary(frame: pd.DataFrame, key: str) -> tuple[int, int]:
    """Return repeated-key rows and keys that map to conflicting values."""
    duplicate_rows = int(frame.duplicated(subset=[key], keep=False).sum())
    value_columns = [column for column in frame.columns if column != key]
    if not value_columns:
        return duplicate_rows, 0
    conflicting_keys = int(
        (frame.groupby(key, dropna=False)[value_columns].nunique(dropna=False) > 1)
        .any(axis=1)
        .sum()
    )
    return duplicate_rows, conflicting_keys


def _csv_info(path: Path) -> tuple[pd.DataFrame, list[str], int]:
    frame = pd.read_csv(path)
    return frame, [str(column) for column in frame.columns], len(frame)


def explore(
    workbook_path: Path,
    reference_dir: Path,
    output_path: Path,
) -> dict[str, Any]:
    """Explore both workbook sheets and references, then write a Markdown report."""
    if workbook_path.suffix.casefold() not in {".xlsx", ".xlsm"}:
        raise ValueError(
            "The assessment requires the original Excel workbook with two sheets. "
            f"Received {workbook_path.name!r} instead."
        )
    if not workbook_path.is_file():
        raise FileNotFoundError(f"Workbook not found: {workbook_path}")

    with pd.ExcelFile(workbook_path, engine="openpyxl") as excel:
        sheet_names = excel.sheet_names
        missing_sheets = [name for name in EXPECTED_SHEETS if name not in sheet_names]
        if missing_sheets:
            raise ValueError(
                f"Workbook is missing required sheets {missing_sheets!r}. "
                f"Actual sheets: {sheet_names!r}"
            )
        sheets = {name: pd.read_excel(excel, sheet_name=name) for name in EXPECTED_SHEETS}
    for name, frame in sheets.items():
        if list(frame.columns) != EXPECTED_COLUMNS:
            raise ValueError(
                f"Unexpected original columns in {name!r}: {list(frame.columns)!r}. "
                f"Expected {EXPECTED_COLUMNS!r}"
            )

    combined = pd.concat(sheets.values(), ignore_index=True)
    country_map, country_columns, country_rows = _csv_info(reference_dir / "country_region.csv")
    fx_rates, fx_columns, fx_rows = _csv_info(reference_dir / "fx_rates_gbp_usd.csv")
    non_products, non_product_columns, non_product_rows = _csv_info(
        reference_dir / "non_product_codes.csv"
    )

    invoice_date = pd.to_datetime(combined["InvoiceDate"], errors="coerce")
    invoice_text = combined["Invoice"].astype("string").str.strip()
    stock_codes = combined["StockCode"].astype("string").str.strip()
    cancellation = invoice_text.str.upper().str.startswith("C", na=False)
    quantity = pd.to_numeric(combined["Quantity"], errors="coerce")
    price = pd.to_numeric(combined["Price"], errors="coerce")

    non_product_code_column = _find_column(non_products, "stock_code")
    listed_codes = set(
        non_products[non_product_code_column].dropna().astype("string").str.strip().str.casefold()
    )
    non_product_mask = stock_codes.str.casefold().isin(listed_codes)

    country_key = _find_column(country_map, "country_raw")
    country_name_column = _find_column(country_map, "country_name")
    country_region_column = _find_column(country_map, "region")
    country_lookup = country_map.assign(
        _key=country_map[country_key].astype("string").str.strip().str.casefold()
    )
    country_mapping = dict(zip(country_lookup["_key"], country_lookup[country_name_column]))
    country_values = combined["Country"].dropna().astype("string").str.strip()
    source_country_keys = country_values.str.casefold()
    unmapped_countries = sorted(
        set(country_values[source_country_keys.map(lambda value: value not in country_mapping)].tolist()),
        key=str.casefold,
    )
    mapped_country_names = source_country_keys.map(country_mapping)
    countries_to_unknown = sorted(
        set(country_values[mapped_country_names.eq("Unknown")].tolist()),
        key=str.casefold,
    )

    fx_date_column = _find_column(fx_rates, "rate_date")
    parsed_fx_dates = pd.to_datetime(fx_rates[fx_date_column], errors="coerce").dropna()
    valid_invoice_dates = invoice_date.dropna().dt.normalize()
    rate_days = pd.DatetimeIndex(parsed_fx_dates.dt.normalize().unique()).sort_values()
    if len(rate_days) and len(valid_invoice_dates):
        prior_rate_exists = rate_days.searchsorted(
            valid_invoice_dates.to_numpy(), side="left"
        ) > 0
        covered = valid_invoice_dates.isin(rate_days) | prior_rate_exists
        fx_covered_count = int(covered.sum())
        fx_uncovered_count = int((~covered).sum())
    else:
        fx_covered_count = 0
        fx_uncovered_count = len(valid_invoice_dates)

    fx_duplicate_rows, fx_conflict_keys = _duplicate_summary(fx_rates, fx_date_column)
    country_duplicate_rows, country_conflict_keys = _duplicate_summary(country_map, country_key)
    code_duplicate_rows, code_conflict_keys = _duplicate_summary(non_products, non_product_code_column)

    stats: dict[str, Any] = {
        "workbook": workbook_path.name,
        "actual_sheet_names": sheet_names,
        "sheet_rows": {name: len(frame) for name, frame in sheets.items()},
        "total_rows": len(combined),
        "columns": [str(column) for column in combined.columns],
        "dtypes": {str(column): str(dtype) for column, dtype in combined.dtypes.items()},
        "missing_by_column": {str(column): int(count) for column, count in combined.isna().sum().items()},
        "exact_duplicate_rows": int(combined.duplicated(subset=EXPECTED_COLUMNS, keep="first").sum()),
        "cancellations": int(cancellation.sum()),
        "negative_quantity_non_cancellations": int((quantity.lt(0) & ~cancellation).sum()),
        "missing_customer_ids": int(combined["Customer ID"].isna().sum()),
        "zero_price_lines": int(price.eq(0).sum()),
        "negative_price_lines": int(price.lt(0).sum()),
        "non_product_lines": int(non_product_mask.sum()),
        "non_product_codes_matched": sorted(
            set(stock_codes[non_product_mask].dropna().str.upper().tolist())
        ),
        "distinct_stock_codes": int(combined["StockCode"].nunique(dropna=True)),
        "distinct_customers": int(combined["Customer ID"].nunique(dropna=True)),
        "unique_countries": sorted(combined["Country"].dropna().astype(str).unique().tolist()),
        "min_invoice_date": invoice_date.min(),
        "max_invoice_date": invoice_date.max(),
        "invalid_invoice_dates": int(invoice_date.isna().sum()),
        "reference_files": {
            "country_region.csv": {"columns": country_columns, "rows": country_rows},
            "fx_rates_gbp_usd.csv": {"columns": fx_columns, "rows": fx_rows},
            "non_product_codes.csv": {"columns": non_product_columns, "rows": non_product_rows},
        },
        "fx_min_date": parsed_fx_dates.min() if len(parsed_fx_dates) else pd.NaT,
        "fx_max_date": parsed_fx_dates.max() if len(parsed_fx_dates) else pd.NaT,
        "countries_missing_mapping": unmapped_countries,
        "countries_mapped_to_unknown": countries_to_unknown,
        "invoice_dates_with_historical_fx": fx_covered_count,
        "invoice_dates_without_historical_fx": fx_uncovered_count,
        "reference_duplicate_rows": {
            "country_region.csv": country_duplicate_rows,
            "fx_rates_gbp_usd.csv": fx_duplicate_rows,
            "non_product_codes.csv": code_duplicate_rows,
        },
        "reference_conflicting_keys": {
            "country_region.csv": country_conflict_keys,
            "fx_rates_gbp_usd.csv": fx_conflict_keys,
            "non_product_codes.csv": code_conflict_keys,
        },
        "extra_patterns": {
            "blank_descriptions": int(combined["Description"].isna().sum()),
            "blank_stock_codes": int(combined["StockCode"].isna().sum()),
            "non_numeric_quantities": int(quantity.isna().sum()),
            "non_numeric_prices": int(price.isna().sum()),
            "zero_quantity_lines": int(quantity.eq(0).sum()),
            "blank_invoice_numbers": int(combined["Invoice"].isna().sum()),
        },
    }
    stats["fx_rate_date_range"] = (
        f"{stats['fx_min_date'].date()} to {stats['fx_max_date'].date()}"
        if pd.notna(stats["fx_min_date"]) and pd.notna(stats["fx_max_date"])
        else "Unavailable"
    )
    stats["invoice_date_range"] = (
        f"{stats['min_invoice_date'].date()} to {stats['max_invoice_date'].date()}"
        if pd.notna(stats["min_invoice_date"]) and pd.notna(stats["max_invoice_date"])
        else "Unavailable"
    )

    def bullet_map(values: dict[str, Any], indent: str = "") -> str:
        return "\n".join(f"{indent}- `{key}`: {value}" for key, value in values.items())

    def csv_table(values: dict[str, dict[str, Any]]) -> str:
        rows = ["| File | Columns | Rows |", "|---|---|---:|"]
        rows.extend(
            f"| `{name}` | {', '.join(f'`{column}`' for column in info['columns'])} | {info['rows']} |"
            for name, info in values.items()
        )
        return "\n".join(rows)

    report = f"""# Preliminary Raw-Data Exploration

These are preliminary raw-data statistics. The script reads source records for inspection and does not clean, reject, deduplicate, or persistently alter them.

## Workbook

- File: `{stats['workbook']}`
- Actual sheets: {', '.join(f'`{sheet}`' for sheet in stats['actual_sheet_names'])}
- Required sheets: {', '.join(f'`{sheet}`' for sheet in EXPECTED_SHEETS)}
- Rows by sheet:
{bullet_map(stats['sheet_rows'], '  ')}
- Combined rows: {stats['total_rows']}
- Original columns: {', '.join(f'`{column}`' for column in stats['columns'])}
- Inferred pandas dtypes:
{bullet_map(stats['dtypes'], '  ')}
- Missing values by column:
{bullet_map(stats['missing_by_column'], '  ')}
- Invoice date range: {stats['invoice_date_range']}

## Preliminary line counts

- Exact duplicate rows across the original eight columns, counting extra copies: {stats['exact_duplicate_rows']}
- Cancellation lines, invoice starts with C: {stats['cancellations']}
- Negative-quantity lines on non-cancellation invoices: {stats['negative_quantity_non_cancellations']}
- Missing customer IDs: {stats['missing_customer_ids']}
- Zero-price lines: {stats['zero_price_lines']}
- Negative-price lines: {stats['negative_price_lines']}
- Non-product stock-code lines matched case-insensitively: {stats['non_product_lines']}
- Matched non-product codes: {stats['non_product_codes_matched']}
- Distinct stock codes: {stats['distinct_stock_codes']}
- Distinct non-null customer IDs: {stats['distinct_customers']}
- Unique non-null country values: {stats['unique_countries']}

## Reference files

{csv_table(stats['reference_files'])}

## Reference checks

- Exchange-rate date range: {stats['fx_rate_date_range']}
- Source country values missing from the mapping: {stats['countries_missing_mapping']}
- Source country values mapped to `Unknown`: {stats['countries_mapped_to_unknown']}
- Valid invoice dates with an exact or prior historical FX rate: {stats['invoice_dates_with_historical_fx']}
- Valid invoice dates with no exact or prior historical FX rate: {stats['invoice_dates_without_historical_fx']}
- Repeated reference-key rows:
{bullet_map(stats['reference_duplicate_rows'], '  ')}
- Reference keys with conflicting values:
{bullet_map(stats['reference_conflicting_keys'], '  ')}

## Other unusual patterns

{bullet_map(stats['extra_patterns'])}

## Interpretation notes

- Historical FX coverage counts invoice dates that have an exact rate or at least one earlier rate. This checks date coverage without applying conversion or changing rows.
- Duplicate reference keys are counted using `rate_date`, `country_raw`, and `stock_code` as the respective keys. Conflicts mean repeated keys have different non-key values.
- The exact-duplicate count reports the number of extra copies beyond the first occurrence.
- No ETL cleaning rule has been applied in this exploration phase.
"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report, encoding="utf-8")
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--workbook", type=Path,
        default=PROJECT_ROOT / "data" / "raw" / "online_retail_II.xlsx",
        help="Path to the original two-sheet Excel workbook.",
    )
    parser.add_argument(
        "--reference-dir", type=Path, default=PROJECT_ROOT / "data" / "reference",
        help="Directory containing the three assessment reference CSV files.",
    )
    parser.add_argument(
        "--output", type=Path, default=PROJECT_ROOT / "reports" / "DATA_EXPLORATION.md",
        help="Markdown report output path.",
    )
    args = parser.parse_args()
    result = explore(args.workbook, args.reference_dir, args.output)
    print(f"Preliminary report written to {args.output}")
    print(f"Workbook rows inspected: {result['total_rows']}")


if __name__ == "__main__":
    main()
