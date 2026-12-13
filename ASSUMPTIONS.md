# Assumptions and Open Decisions

## Phase 2 decisions

These choices govern the local reports. The earlier exploration notes below describe what was known before cleaning.

- **R1** The original workbook under `data/raw/` is the raw audit file. Sheet order follows the assessment, then ascending worksheet row. Keep the first match across all eight original fields, even when the next copy is on another sheet. Empty cells count as equal for duplicate detection. Only empty cells are treated as missing so literal text survives.
- **R2** Apply the leading C test to the invoice as supplied. Keep the original sign even for cancellations. For reporting, exclude stock write-offs from sales because they represent inventory movement. Gross transaction value sums all retained signed lines, including inventory movement.
- **R3** Reserve integer -1 for cash customers. Count distinct known IDs across all retained lines. Cash contributes to sales but is excluded from individual analysis.
- **R4** Trim and case-fold only for lookup. The supplied M and m have different wording but identical treatment. Prefer the matching spelling for the reason. All listed codes remain eligible for overall net sales subject to R2 and R5. Product-only sales exclude all listed codes. This distinction is our interpretation of overall revenue.
- **R5** Treat every zero price as a free sample even if another flag applies. Reject prices below zero only after deduplication.
- **R6** Keep signed Decimal line values. Round aggregated totals once to cents with ROUND_HALF_UP (ties away from zero). Use invoice calendar months, rank by unrounded product USD grouped by stock code as text, and break ties by ascending code.
- **R7** Use the workbook calendar day without time-zone conversion. Count each prior-date match as one informational event. A missing historical rate stops the run.
- **R8** Use exact reference keys. Count Unknown mappings separately from other renamed countries so each changed row has one R8 event. Keep the original Country.
- **Descriptions** Preserve blanks. For the future dimension choose the most frequent non-empty trimmed description per stock code among retained rows, breaking ties alphabetically by Unicode order. Leave the name null when none exists. No dimension is built here.
- **Audit** Count events at the time of each rule, including classifications on rows later rejected. R6 and ordinary exact lookups produce no issues. Reports use the final population for revenue.

This file records choices where the assessment leaves room for interpretation. No cleaning assumptions have been applied in Phase 1.

## Phase 1 assessment interpretation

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
