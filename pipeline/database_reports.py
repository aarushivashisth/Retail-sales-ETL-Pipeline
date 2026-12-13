"""Render the two latest committed SQL snapshots side by side."""
import json


def database_reports(engine, run_id):
    with engine.connect() as conn:
        runs = conn.exec_driver_sql("""
            SELECT run_id, duration_seconds, load_seconds, validation_json
            FROM etl_run_log WHERE status='SUCCESS' ORDER BY started_at DESC LIMIT 2
        """).all()[::-1]
        history = conn.exec_driver_sql("SELECT COUNT(*) FROM etl_run_log").scalar_one()
        failures = conn.exec_driver_sql("""
            SELECT run_id,error_summary FROM etl_run_log
            WHERE status='FAILED' ORDER BY started_at DESC LIMIT 3""").all()
    if runs[-1].run_id != run_id:
        raise RuntimeError("Concurrent refresh")
    data = [json.loads(row.validation_json) for row in runs]
    latest = data[-1]
    summary = ["# MySQL load summary", "", "| Successful run (oldest first) | Load seconds | ETL seconds |",
               "|---|---:|---:|"]
    for row in runs:
        summary.append(f"| {row.run_id} | {row.load_seconds} | {row.duration_seconds} |")
    summary.extend(["", "Load includes dimension preparation, deletes and inserts. ETL includes SQL checks through the success update before commit. See ETL_RUN_SUMMARY.md for elapsed time including commit and report preparation.",
                    "", f"etl_run_log has {history:,} attempts. Its primary key is run_id.",
                    "fact_invoice_line uses fact_key and references dim_customer, dim_product, dim_country and dim_date by their respective customer_key, product_key, country_key and date_key primary keys.",
                    "data_quality_issue uses issue_key and preserves rejected source IDs independently.",
                    "", "Recent logged failures", ""])
    summary.extend([f"- {key} — {error}" for key, error in failures] or ["None recorded."])
    validation = ["# MySQL validation", "", "Column order follows the successful run IDs below.",
                  "", "| Check | " + " | ".join(r.run_id for r in runs) + " |",
                  "|---|" + "---:|" * len(runs)]
    for section in ["counts", "rules", "revenue", "ranking"]:
        def entries(snapshot):
            values = snapshot[section]
            if section == "ranking":
                return {f"March 2011 #{i} USD": f"{code} / {amount}"
                        for i, (code, amount, _) in enumerate(values, 1)}
            if section == "revenue":
                return {name + " GBP / USD": " / ".join(pair[:2]) for name, pair in values.items()}
            return {key: f"{value:,}" for key, value in values.items()}
        columns = [entries(snapshot) for snapshot in data]
        for key in sorted(set().union(*columns)):
            validation.append(f"| {key} | " + " | ".join(col.get(key, "-") for col in columns) + " |")
    comparison = "One successful load. Repeat verification pending."
    if len(data) == 2:
        comparison = ("Idempotency verified for the compared measures. Both snapshots match."
                      if data[0] == latest else "Snapshots differ. Check inputs before claiming idempotency.")
    validation.extend(["", "Passed SQL counts, integrity checks, exact Python revenue and ranking comparisons. "
                       "XOR values summarize source and event identifiers and can have collisions.", "", comparison])
    return "\n".join(summary + [""] + validation), "\n".join(validation)
