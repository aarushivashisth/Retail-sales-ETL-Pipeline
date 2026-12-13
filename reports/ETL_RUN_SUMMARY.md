# Phase 3 execution

- Run ID — `3a0365e9dbaf4b259d6f47cddbeaab6f`
- Status — SUCCESS — validation passed
- Start — 2026-12-13T07:56:12.970692+00:00
- End — 2026-12-13T08:12:49.242605+00:00
- Duration — 996.27 seconds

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
