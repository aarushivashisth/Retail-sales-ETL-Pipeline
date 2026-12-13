"""Compare MySQL results with the independent in-memory transformation."""
from collections import Counter
from decimal import Decimal

from .extract import PROJECT_ROOT


class Mismatch(Exception):
    """Message contains only the failed check name."""


def check(name, actual, expected):
    if actual != expected:
        raise Mismatch(name)


def reconcile(conn, df, dims, audit, expected):
    queries = (PROJECT_ROOT / "sql/validation_queries.sql").read_text(encoding="utf-8").split(";")
    results = [conn.exec_driver_sql(q).all() for q in queries if q.strip()]
    counts = {}
    for rows in results[:4]:
        counts.update({key: int(value) for key, value in rows[0]._mapping.items()})
    required = {table: len(rows) for table, rows in dims.items()}
    required.update(fact_invoice_line=len(df), distinct_sources=len(df),
                    data_quality_issue=sum(audit.counts.values()), placeholders=1,
                    known_customers=df.loc[~df.is_placeholder_customer, "customer_id"].nunique(),
                    cancellations=df.is_cancellation.sum(), writeoffs=df.is_stock_writeoff.sum(),
                    zero_prices=df.is_free_sample.sum(), non_products=df.is_non_product.sum(),
                    signed_units=df.Quantity.sum(), row_sum=df.excel_row.sum(),
                    duplicate_sources=0, negative_prices=0, future_fx=0, invalid_amounts=0,
                    orphans=0, inconsistent_dimensions=0)
    for key, value in required.items():
        check(key, counts[key], value)
    rules = Counter()
    for (rule, _), count in audit.counts.items():
        rules[rule] += count
    actual = Counter(dict(results[4]))
    check("audit rules", actual, rules)
    totals, ranking = expected
    revenue = {}
    for name, gbp, usd, shown_gbp, shown_usd in results[5]:
        check(name, (gbp or Decimal(0), usd or Decimal(0)), totals[name])
        revenue[name] = [str(shown_gbp), str(shown_usd), str(gbp), str(usd)]
    check("March ranking", [(code, amount) for code, amount, _ in results[6]], ranking)
    return dict(counts=counts, rules={f"R{i}": actual[f"R{i}"] for i in range(1, 9)},
                revenue=revenue, ranking=[[code, str(shown), str(amount)]
                                          for code, amount, shown in results[6]])
