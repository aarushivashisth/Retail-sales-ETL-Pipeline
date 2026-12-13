# Phase 2 execution

- Run ID — `3748d1a282b44fb689634670ad3653b6`
- Status — SUCCESS — validation passed
- Start — 2026-12-13T07:33:33.178370+00:00
- End — 2026-12-13T07:35:57.412509+00:00
- Duration — 144.23 seconds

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
