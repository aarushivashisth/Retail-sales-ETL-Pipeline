# MySQL validation

Both runs committed successfully. The first load took 206.285 seconds within 394.19 seconds overall. The repeat took 833.034 seconds within 996.27 seconds overall. No database errors or warnings were reported. See [load summary](DATABASE_LOAD_SUMMARY.md) for the keys and two history entries.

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
