from decimal import Decimal
from io import StringIO

import pandas as pd
import pytest

from pipeline.explore import EXPECTED_COLUMNS
from pipeline.quality import Audit
from pipeline.run import metrics, money
from pipeline.transform import transform
from pipeline.validation import validate
from pipeline.extract import reference, transactions
from pipeline.explore import EXPECTED_SHEETS


def test_sheet_addresses_and_literal_text(tmp_path):
    path = tmp_path / "sample.xlsx"
    frame = pd.DataFrame([["001", "A", "NA", 1, pd.Timestamp("2011-03-04"), 1, None, "UK"]],
                         columns=EXPECTED_COLUMNS)
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        for sheet in EXPECTED_SHEETS:
            frame.to_excel(writer, sheet_name=sheet, index=False)
    result = transactions(path)
    assert result.source_id.tolist() == [sheet + ":2" for sheet in EXPECTED_SHEETS]
    assert result.Invoice.eq("001").all() and result.Description.eq("NA").all()


def test_missing_sheet(tmp_path):
    path = tmp_path / "missing.xlsx"
    pd.DataFrame({"A": [1]}).to_excel(path)
    with pytest.raises(ValueError, match="Missing sheet"):
        transactions(path)


@pytest.mark.parametrize("content", ["code,wrong\nA,B", "code,name\nA,B\nA,C"])
def test_bad_reference(tmp_path, content):
    (tmp_path / "ref.csv").write_text(content, encoding="utf-8")
    with pytest.raises(ValueError):
        reference(tmp_path, "ref.csv", "code name")


def execute(*changes):
    base = dict(zip(EXPECTED_COLUMNS, ["10", "A", "Toy", 3, pd.Timestamp("2011-03-04 10:00"),
                                       0.1, 123, "UK"]))
    df = pd.DataFrame([base | change for change in changes])
    df["source_sheet"] = [f"Sheet{i}" for i in df.index]
    df["excel_row"] = 2
    df["source_id"] = df.source_sheet + ":2"
    refs = (pd.Series({"POST": "Shipping"}),
            pd.Series([Decimal("1.5"), Decimal("1.9")], index=pd.to_datetime(["2011-03-04", "2011-03-07"])),
            pd.DataFrame({"country_name": ["United Kingdom", "Unknown"],
                          "region": ["Europe", "Unknown"]}, index=["UK", "Unspecified"]))
    stream = StringIO()
    audit = Audit(stream)
    result = transform(df, audit, refs)
    validate(result, audit)
    return result, audit, stream.getvalue()


def test_duplicates_and_one_difference():
    df, audit, log = execute({}, {}, {"Description": "Other"})
    assert list(df.source_id) == ["Sheet0:2", "Sheet2:2"]
    assert "Sheet1:2,Sheet0:2" in log
    assert audit.rejected == 1


@pytest.mark.parametrize("invoice,qty,cancel,writeoff", [
    ("C1", -1, True, False), ("C2", 1, True, False), ("2", -1, False, True), ("3", 1, False, False)])
def test_flags(invoice, qty, cancel, writeoff):
    row = execute({"Invoice": invoice, "Quantity": qty})[0].iloc[0]
    assert row.is_cancellation == cancel
    assert row.is_stock_writeoff == writeoff
    assert row.sales_eligible == (not writeoff)
    assert row.gross_gbp == Decimal("0.1") * qty


def test_cash_charge():
    df, audit, log = execute({"Customer ID": None, "StockCode": "pOsT"})
    row = df.iloc[0]
    assert row.customer_id == -1 and row.is_placeholder_customer
    assert row.is_non_product and row.sales_eligible and not row.product_eligible
    assert "missing ID" in log and "Shipping" in log


def test_prices_and_reconciliation():
    df, audit, log = execute({}, {"Price": -2}, {"Price": -2}, {"Price": 0})
    assert len(df) == 4 - audit.rejected == 2
    assert df.iloc[1].is_free_sample and not df.iloc[1].sales_eligible
    assert "negative price" in log and "-2" in log
    audit.rows["R7"] += 1
    with pytest.raises(ValueError, match="R7"):
        validate(df, audit)


def test_exact_and_weekend():
    df, audit, _ = execute({}, {"InvoiceDate": pd.Timestamp("2011-03-06")})
    assert len(df) == 2 and audit.counts["R7", "fallback"] == 1
    assert df.fx_rate_date.eq(pd.Timestamp("2011-03-04")).all()
    assert df.gross_usd.tolist() == [Decimal("0.45")] * 2
    df.loc[0, "fx_rate_date"] = pd.Timestamp("2011-03-07")
    with pytest.raises(ValueError, match="Future"):
        validate(df, audit)


def test_no_prior():
    with pytest.raises(ValueError, match="No historical"):
        execute({"InvoiceDate": pd.Timestamp("2011-03-03")})


def test_unknown():
    df, _, _ = execute({"Country": "Unspecified"})
    assert df.iloc[0].country_name == df.iloc[0].region == "Unknown"


def test_unmapped():
    with pytest.raises(ValueError, match="Unmapped"):
        execute({"Country": "Missing"})


def test_signed_revenue_and_rounding():
    df, _, _ = execute({}, {"Invoice": "C4", "Quantity": -1},
                       {"Quantity": -3}, {"StockCode": "POST", "Customer ID": None})
    report = metrics(df)
    assert "| Net sales | 0.50 | 0.75 |" in report
    assert "| A | 0.30 |" in report
    assert money(Decimal("1.005")) == "1.01"
