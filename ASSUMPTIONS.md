# Assumptions and Open Decisions

This file records choices where the assessment leaves room for interpretation. No cleaning assumptions have been applied in Phase 1.

## Assessment interpretation

- The workbook must retain both sheets, named `Year 2009-2010` and `Year 2010-2011`. Phase 1 reads them without modifying the original workbook.
- FX exploration treats a date as covered when it has a same-day rate or any earlier rate. Actual conversion must select the most recent prior rate and record its source date, as R7 specifies.
- Preliminary duplicate reporting counts extra copies beyond the first occurrence across all original eight columns. R1 implementation and result reporting will be verified against the assessment wording before use.
- The assessment says two country values map to `Unknown`. The reference file and raw country values will be inspected in the exploration report. The mapping will be followed without guessing.
- The assessment names a distinct count of invoices for the API summary but does not define whether this means distinct invoice identifiers or invoice lines. This should be decided and documented before implementing the endpoint.

## Data-specific findings

- All raw non-null country values in the workbook have a key in `country_region.csv`. `European Community` and `Unspecified` map to `Unknown`, matching the assessment's note that two values do so.
- The supplied reference tables have no repeated keys under `country_raw`, `rate_date`, and `stock_code`, respectively, and no conflicting duplicate keys.
- Every valid invoice date has an exact FX rate or at least one rate before it. The exploration report counts source rows with historical coverage. Actual conversion still needs a validated prior-rate lookup in R7.
- The FX reference date range extends through 2012-01-31, after the latest observed invoice date of 2011-12-09. Future rates must not be used for conversion.
- The preliminary exact-duplicate statistic is 34,335 extra copies beyond the first occurrence. Final R1 reporting should use the same explicit definition and be checked after implementing the rule.
- The workbook contains 4,382 blank descriptions. No treatment decision is made in Phase 1 because the assessment does not prescribe one.
