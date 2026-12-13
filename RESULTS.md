# Retail sales results

## API reconciliation for the submitted snapshot

[Live MySQL checks](reports/API_VERIFICATION.md) passed for all five routes. March's five codes and amounts, December revenue and all audit counts matched the figures below. December had 1,885 eligible invoices and 341,554 net product units. Independent SQL matched buyer 12370 and December 2010 through January 2011 both overall and for Western Europe. These checks apply to the snapshot below.

MySQL reconciled for run `3a0365e9dbaf4b259d6f47cddbeaab6f`.

Phase 5 repeated the read-only API checks successfully. A future pipeline run replaces this report and requires a separate API check.

## Counting populations

[Raw exploration](reports/DATA_EXPLORATION.md) found 19,494 cancellation lines, 3,457 other negative quantities, 243,007 blank IDs, 5,786 listed charges, 6,202 zero prices and five negative prices before deduplication. Use the post-R1 numbers below for the assessment. R2 counts lines, not distinct invoices.

Only R1 copies and R5 negative prices leave the dataset. R5 affected 6,019 rows including 6,014 retained samples. Across rules, 456,342 events refer to 436,208 distinct source rows including rejections.

Counts reflect each processing stage. R4 excludes lines from product revenue only.
R5 keeps free samples and rejects negative prices. One row can generate several events.
R8 lists Unknown separately from other name changes.

| Stage | Rows remaining | Events | Event breakdown |
|---|---:|---:|---|
| Raw | 1,067,371 | 0 |  |
| R1 | 1,033,036 | 34,335 | duplicate 34,335 |
| R2 | 1,033,036 | 22,497 | cancellation 19,104, write-off 3,393 |
| R3 | 1,033,036 | 235,151 | missing ID 235,151 |
| R4 | 1,033,036 | 5,674 | non-product 5,674 |
| R5 | 1,033,031 | 6,019 | zero price 6,014, negative price 5 |
| R6 | 1,033,031 | 0 |  |
| R7 | 1,033,031 | 133,419 | fallback 133,419 |
| R8 | 1,033,031 | 19,247 | renamed 18,434, Unknown 813 |

- Rejected including duplicates — 34,340
- Total events across rules — 456,342

## Final retained population

Distinct known customers after R8 — 5,942
Retained non-product rows — 5,674
Retained blank descriptions — 4,275

| Signed measure | GBP | USD |
|---|---:|---:|
| All retained transactions | 19,014,209.84 | 30,014,787.73 |
| Net sales | 19,014,209.84 | 30,014,787.73 |
| Product-only net sales | 18,932,945.36 | 29,888,761.09 |
| December 2010 net sales | 746,723.61 | 1,169,989.72 |
| December 2010 products | 758,167.09 | 1,188,446.56 |

## March 2011 top products

| Stock code | USD |
|---|---:|
| 22423 | 27,178.96 |
| 85099B | 16,316.73 |
| 47566 | 14,675.35 |
| 85099F | 9,431.88 |
| 85123A | 8,958.84 |

Net sales include signed cancellations and eligible charges, excluding write-offs.
Amounts use half-up rounding after aggregation. See ASSUMPTIONS.md for decisions.

# MySQL validation

Column order follows the successful run IDs below.

| Check | 28b40cf69ad948b08f61706aedcb12e9 | 3a0365e9dbaf4b259d6f47cddbeaab6f |
|---|---:|---:|
| affected_sources | 436,208 | 436,208 |
| cancellations | 19,104 | 19,104 |
| data_quality_issue | 456,342 | 456,342 |
| dim_country | 43 | 43 |
| dim_customer | 5,943 | 5,943 |
| dim_date | 739 | 739 |
| dim_product | 5,305 | 5,305 |
| distinct_sources | 1,033,031 | 1,033,031 |
| duplicate_sources | 0 | 0 |
| event_xor | 1,807,487,977 | 1,807,487,977 |
| fact_invoice_line | 1,033,031 | 1,033,031 |
| future_fx | 0 | 0 |
| inconsistent_dimensions | 0 | 0 |
| invalid_amounts | 0 | 0 |
| known_customers | 5,942 | 5,942 |
| negative_prices | 0 | 0 |
| non_products | 5,674 | 5,674 |
| orphans | 0 | 0 |
| placeholders | 1 | 1 |
| row_sum | 281,096,798,399 | 281,096,798,399 |
| signed_units | 10,409,774 | 10,409,774 |
| source_xor | 3,193,685,734 | 3,193,685,734 |
| writeoffs | 3,393 | 3,393 |
| zero_prices | 6,014 | 6,014 |
| R1 | 34,335 | 34,335 |
| R2 | 22,497 | 22,497 |
| R3 | 235,151 | 235,151 |
| R4 | 5,674 | 5,674 |
| R5 | 6,019 | 6,019 |
| R6 | 0 | 0 |
| R7 | 133,419 | 133,419 |
| R8 | 19,247 | 19,247 |
| December 2010 net sales GBP / USD | 746723.61 / 1169989.72 | 746723.61 / 1169989.72 |
| Net sales GBP / USD | 19014209.84 / 30014787.73 | 19014209.84 / 30014787.73 |
| Product-only net sales GBP / USD | 18932945.36 / 29888761.09 | 18932945.36 / 29888761.09 |
| March 2011 #1 USD | 22423 / 27178.96 | 22423 / 27178.96 |
| March 2011 #2 USD | 85099B / 16316.73 | 85099B / 16316.73 |
| March 2011 #3 USD | 47566 / 14675.35 | 47566 / 14675.35 |
| March 2011 #4 USD | 85099F / 9431.88 | 85099F / 9431.88 |
| March 2011 #5 USD | 85123A / 8958.84 | 85123A / 8958.84 |

Passed SQL counts, integrity checks, exact Python revenue and ranking comparisons. XOR values summarize source and event identifiers and can have collisions.

Idempotency verified for the compared measures. Both snapshots match.
