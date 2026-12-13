"""Run the warehouse refresh with python -m pipeline.run."""
import argparse

from api.database import create_database_engine
from . import load
from .database_validation import Mismatch
from .database_reports import database_reports
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from time import perf_counter
from uuid import uuid4

from .extract import DATA, PROJECT_ROOT, references, transactions
from .quality import Audit
from .transform import transform
from .validation import validate

REPORTS = PROJECT_ROOT / "reports"


def money(value):
    return f"{value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP):,.2f}"


def calculate(df):
    totals_by_name = {}
    dates = df.InvoiceDate
    december = dates.between("2010-12-01", "2011-01-01", inclusive="left")
    march = dates.between("2011-03-01", "2011-04-01", inclusive="left")
    customers = df.loc[~df.is_placeholder_customer, "customer_id"].nunique()
    lines = [f"Distinct known customers after R8 — {customers:,}",
             f"Retained non-product rows — {df.is_non_product.sum():,}",
             f"Retained blank descriptions — {df.Description.isna().sum():,}",
             "", "| Signed measure | GBP | USD |", "|---|---:|---:|"]
    for label, mask in [("All retained transactions", slice(None)),
                        ("Net sales", df.sales_eligible),
                        ("Product-only net sales", df.product_eligible),
                        ("December 2010 net sales", december & df.sales_eligible),
                        ("December 2010 products", december & df.product_eligible)]:
        gbp, usd = (sum(df.loc[mask, col], Decimal(0)) for col in ["gross_gbp", "gross_usd"])
        totals_by_name[label] = gbp, usd
        lines.append(f"| {label} | {money(gbp)} | {money(usd)} |")
    products = df.loc[march & df.product_eligible, ["StockCode", "gross_usd"]]
    totals = products.groupby(products.StockCode.astype(str)).gross_usd.sum()
    lines.extend(["", "## March 2011 top products", "", "| Stock code | USD |", "|---|---:|"])
    ranking = list(totals.sort_values(ascending=False, kind="stable").head(5).items())
    for code, total in ranking:
        lines.append(f"| {code} | {money(total)} |")
    return "\n".join(lines), (totals_by_name, ranking)


def metrics(df):
    return calculate(df)[0]


def stages(audit):
    lines = ["| Stage | Rows remaining | Events | Event breakdown |", "|---|---:|---:|---|"]
    for rule, rows in audit.rows.items():
        counts = {key: n for (r, key), n in audit.counts.items() if r == rule}
        detail = ", ".join(f"{key} {n:,}" for key, n in counts.items())
        lines.append(f"| {rule} | {rows:,} | {sum(counts.values()):,} | {detail} |")
    lines.extend(["", f"- Rejected including duplicates — {audit.rejected:,}",
                  f"- Total events across rules — {sum(audit.counts.values()):,}"])
    return "\n".join(lines)


def publish(path, content):
    temp = path.with_suffix(".tmp")
    temp.write_text(content + "\n", encoding="utf-8")
    temp.replace(path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch-size", type=int, default=5000)
    args = parser.parse_args()
    engine = None
    logged = committed = False
    started = datetime.now(timezone.utc)
    clock = perf_counter()
    run_id = uuid4().hex
    folder = DATA / "processed"
    REPORTS.mkdir(exist_ok=True)
    status = "FAILED"
    step = "opening audit"
    audit = None
    try:
        folder.mkdir(exist_ok=True)
        temp = folder / "issues.tmp"
        with temp.open("w", encoding="utf-8", newline="") as stream:
            audit = Audit(stream)
            step = "checking MySQL schema"
            engine = create_database_engine()
            load.initialize(engine)
            load.start_run(engine, run_id, started)
            logged = True
            step = "reading references"
            refs = references()
            step = "extracting and transforming workbook"
            print(run_id, step, flush=True)
            df = transform(transactions(), audit, refs)
            step = "validation"
            validate(df, audit)
            step = "calculating metrics"
            results, expected = calculate(df)
        step = "loading and validating MySQL"
        load.refresh(engine, df, audit, temp, run_id, clock, args.batch_size, expected)
        committed = True
        step = "publishing reports"
        temp.replace(folder / "issues.csv")
        summary_db, validation = database_reports(engine, run_id)
        publish(REPORTS / "DATABASE_LOAD_SUMMARY.md", summary_db)
        publish(REPORTS / "DATABASE_VALIDATION.md", validation)
        report = f"""# Retail sales results

MySQL reconciled for run `{run_id}`. This command does not verify the API.
The historical reports/API_VERIFICATION.md applies only to its recorded run.

Counts reflect each processing stage. R4 excludes lines from product revenue only.
R5 keeps free samples and rejects negative prices. One row can generate several events.
R8 lists Unknown separately from other name changes.

{stages(audit)}

## Final retained population

{results}

Net sales include signed cancellations and eligible charges, excluding write-offs.
Amounts use half-up rounding after aggregation. See ASSUMPTIONS.md for decisions."""
        publish(REPORTS / "TRANSFORMATION_RESULTS.md", report)
        publish(PROJECT_ROOT / "RESULTS.md", report + "\n\n" + validation)
        status = "SUCCESS — validation passed"
    except Exception as exc:
        detail = str(exc) if isinstance(exc, Mismatch) else type(exc).__name__
        status = f"FAILED while {step} — {detail}"
        if committed:
            status += " (warehouse already committed)"
        elif logged:
            try:
                with engine.begin() as conn:
                    load.finish(conn, run_id, clock, audit, error=status)
            except Exception:
                status += " (could not update MySQL log)"
        raise SystemExit(status) from None
    finally:
        if engine is not None:
            engine.dispose()
        summary = f"""# Phase 3 execution

- Run ID — `{run_id}`
- Status — {status}
- Start — {started.isoformat()}
- End — {datetime.now(timezone.utc).isoformat()}
- Duration — {perf_counter() - clock:.2f} seconds

{stages(audit) if audit else 'No counts available.'}"""
        publish(REPORTS / "ETL_RUN_SUMMARY.md", summary)
        publish(folder / "latest.log", summary)
        print(summary.replace("—", "-"))


if __name__ == "__main__":
    main()
