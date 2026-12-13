# Phase 3 transformation results

MySQL reconciled for run `3a0365e9dbaf4b259d6f47cddbeaab6f`. See [API verification](API_VERIFICATION.md) for the subsequent checks on this snapshot.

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
