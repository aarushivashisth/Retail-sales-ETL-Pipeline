# Assessment compliance

The supplied assessment governs this review. Sections 1–2 cover extraction, 3 covers cleaning, 4 covers MySQL, 5 covers FastAPI and 6–8 cover delivery, evaluation and disclosure. Paths start at the repository root.

**Evidence key** — [raw profile](DATA_EXPLORATION.md), [results](../RESULTS.md), [two SQL snapshots](DATABASE_VALIDATION.md), [load history](DATABASE_LOAD_SUMMARY.md), [live requests](API_VERIFICATION.md), [local checks](../docs/TESTING.md). Verified figures refer to the submitted workbook. Reviewed means the artifact or code was inspected. Choices reflect [documented interpretations](../ASSUMPTIONS.md).

| Section | Requirement | Implementation file | Verification evidence | Status | Limitation or choice |
|---|---|---|---|---|---|
| Extraction §1–2 | Read Year 2009-2010 and Year 2010-2011 as one history | pipeline/extract.py | Raw profile 525,461 + 541,910 | Verified | Fixed column order |
| Extraction | Preserve original rows under data/raw | pipeline/extract.py, README.md | Workbook opened for reading, sheet and numeric row retained | Reviewed | Original workbook is the archive, supplied locally |
| Extraction | Use country_region, fx_rates_gbp_usd and non_product_codes CSVs | pipeline/extract.py | Profile 43, 581 and 12 rows respectively, reference tests | Verified | Authorized copies required |
| Extraction | Single command and repeatability | pipeline/run.py, pipeline/load.py | python -m pipeline.run, two successful loads | Verified | Full replacement, one writer |
| Transformation §3 | R1 keep first exact eight-field match | pipeline/transform.py | test_duplicates_and_one_difference, 34,335 copies | Verified | Sheet order then row |
| Transformation | R2 distinguish C invoices and other negative units | pipeline/transform.py | test_flags, 19,104 cancellations and 3,393 write-offs | Verified | Signed cancellations count in sales |
| Transformation | R3 keep cash under one placeholder, exclude per buyer | pipeline/transform.py, api/queries.py | 235,151 assignments, 5,942 known and one placeholder, -1 returns 404 | Verified | Reserved -1 |
| Transformation | R4 retain listed charges, ignore case, exclude from product revenue | pipeline/transform.py | test_cash_charge, 5,674 flagged | Verified | Eligible charges included overall |
| Transformation | R5 keep samples out of revenue, log and reject negative prices | pipeline/transform.py | test_prices_and_reconciliation, 6,014 samples and 5 rejects | Verified | Counts can overlap other rules |
| Transformation | R6 signed quantity times GBP price, round last | pipeline/transform.py, pipeline/run.py | Decimal rounding test, SQL invalid_amounts zero | Verified | Half-up display |
| Transformation | R7 GBP to USD with same-day or latest prior rate and stored date | pipeline/extract.py, pipeline/transform.py, pipeline/load.py | Weekend and no-prior tests, 133,419 fallbacks, zero future dates | Verified | Missing history halts load |
| Transformation | R8 map country and region, keep both Unknown values | pipeline/transform.py | Raw profile and SQL checks, 813 Unknown events | Verified | Unexpected missing key stops run |
| Transformation | Log rejections and corrections by rule and row | pipeline/quality.py, pipeline/load.py | SQL 456,342 events on 436,208 sources | Verified | Also records classifications |
| Transformation | Explain choices by rule | ASSUMPTIONS.md | R1–R8, API and warehouse decisions | Reviewed | Revenue scope is an interpretation |
| Database §4 | Customer, product, country and date dimensions | sql/schema.sql | SQL counts 5,943 / 5,305 / 43 / 739 | Verified | Country keyed by raw value |
| Database | Invoice-line fact with PK and four FKs | sql/schema.sql | 1,033,031 facts, zero orphans or duplicate addresses | Verified | Snapshot keys regenerated |
| Database | DECIMAL money, DATE dates, useful indexes | sql/schema.sql | Scale guard, exact sums, date/product, customer/time and country/date indexes | Verified | Index performance unbenchmarked |
| Database | Quality table with rule, source, reason and action | sql/schema.sql, pipeline/quality.py | Rule totals match Python | Verified | Rejected lines have no fact |
| Database | Idempotent transactional load | pipeline/load.py, pipeline/database_validation.py | Two matching comparisons, forced SQLite rollback | Verified | Aggregate comparison, no MySQL crash test |
| API §5 | GET /health returns status and connectivity | api/main.py | Live SELECT 1, synthetic failure responses | Verified | Local service |
| API | GET /customers/{customer_id}/summary returns ID, country, region, first and last dates, invoices, GBP and USD spend | api/queries.py, api/schemas.py | Buyer 12370 matched independent SQL, unknown and -1 returned 404 | Verified | Latest retained geography |
| API | GET /products/top ranks code, description and USD revenue for month | api/queries.py, api/main.py | March top five matched, default 10, tests enforce 1–100 | Verified | Exact stock code identity |
| API | GET /kpis/monthly returns month, invoices, units and both revenues with optional region | api/queries.py | Two months matched independent SQL overall and for Western Europe | Verified | Signed product units, empty months omitted |
| API | GET /data-quality/summary groups by rule | api/queries.py, api/main.py | Eight counts and both totals matched | Verified | R6 shown as zero |
| API | SQL aggregation and 422 for malformed months | api/queries.py, api/main.py, tests/test_api.py | SUM, COUNT DISTINCT and GROUP BY reviewed, boundary tests passed | Verified | Extreme dates tested offline |
| Submission §6–8 | Setup, pipeline, API and curl examples | README.md | Commands checked against entry points and live request paths | Reviewed | Fresh MySQL install untested |
| Submission | Required figures, R4/R5 exclusions, distinct buyers, total and December revenue, March top five, issue counts | RESULTS.md | Stage counts and SQL snapshot comparison | Verified | Historical run IDs retained |
| Submission | CREATE TABLE statements and at least two unit tests | sql/schema.sql, tests/test_pipeline.py | Seven tables, R2 and R7 cases included in 44 passes | Verified | Remote CI pending |
| Submission | Python, MySQL, FastAPI and transparent AI use | requirements.txt, docs/AI_USAGE.md | Source and phase disclosures reviewed | Reviewed | Candidate walkthrough remains personal |
| Submission | Deliver Git link or archive | reports/SUBMISSION_CHECKLIST.md | Local working tree only | Pending | Owner publication and delivery |

GitHub Actions is an additional check. Local tests cannot establish a remote result. No score is inferred.
