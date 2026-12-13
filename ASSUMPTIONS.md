# Assumptions and decisions

## Final API boundaries

R3 uses a signed MySQL INT. Positive IDs up to 2,147,483,647 are valid inputs. Unknown IDs in range and the reserved -1 return 404. Other invalid IDs return 422.

R6 and R7 use four-digit calendar years 0001 through 9999. Valid months beyond the data return no rows. The exclusive bound after 9999-12 is the integer 100000101, never a date passed to MySQL. The phase headings below record when decisions were made.

## Phase 4 reporting decisions

Part 4 specifies metrics and routes. These definitions resolve details left open.

- R2 and R5. Count distinct invoice_number among sales_eligible lines in each group. Signed cancellations count for spend, invoice counts and first and last dates. Write-offs and free samples contribute nothing. Buyers with retained history but no eligible sales get null dates and zero totals.
- R3 and R8. Exclude -1 from individual results. Include cash in monthly and product reporting. Use the latest retained line for geography even if ineligible for spend, with descending timestamp, source sheet and numeric Excel row. Monthly region uses line geography. An invoice spanning two regions counts once in each filtered result and once overall per month. Region names are case-sensitive, including Unknown. Omission means all regions.
- R4. Eligible charges count toward spend, sales and invoice counts. Net units sum signed product_eligible quantities only. Product rankings use the same flag.
- R6 and R7. Sum stored exact amounts, round once in MySQL and serialize Decimal as fixed two-place strings. Rank before rounding. Use inclusive calendar months, omit months without eligible lines and return empty lists for no matches. Default to 10 products and cap the limit at 100.
- R1 through R8. Count audit events independently of facts. Show zero for absent rules and count affected source IDs once across rules.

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
- **Descriptions** Preserve blanks. For the product dimension choose the most frequent non-empty trimmed description per stock code among retained rows, breaking ties alphabetically by Unicode order. Use `[No description]` when none exists. Keep each original fact description including SQL NULL for a missing value.
- **Audit** Count events at the time of each rule, including classifications on rows later rejected. R6 and ordinary exact lookups produce no issues. Reports use the final population for revenue.

This file records choices where the assessment leaves room for interpretation. No cleaning assumptions have been applied in Phase 1.

## Phase 1 assessment interpretation

- The workbook must retain both sheets, named `Year 2009-2010` and `Year 2010-2011`. Phase 1 reads them without modifying the original workbook.
- FX exploration treats a date as covered when it has a same-day rate or any earlier rate. Actual conversion must select the most recent prior rate and record its source date, as R7 specifies.
- Preliminary duplicate reporting counts extra copies beyond the first occurrence across all original eight columns. R1 implementation and result reporting were verified in Phase 2.
- The assessment says two country values map to `Unknown`. The reference file and raw country values were inspected in the exploration report. The mapping will be followed without guessing.
- The assessment asks for the number of invoices. Phase 4 resolves this as distinct eligible identifiers.

## Data-specific findings

- All raw non-null country values in the workbook have a key in `country_region.csv`. `European Community` and `Unspecified` map to `Unknown`, matching the assessment's note that two values do so.
- The supplied reference tables have no repeated keys under `country_raw`, `rate_date`, and `stock_code`, respectively, and no conflicting duplicate keys.
- Every valid invoice date has an exact FX rate or at least one rate before it. The exploration report counts source rows with historical coverage. R7 implements that backward lookup.
- The FX reference date range extends through 2012-01-31, after the latest observed invoice date of 2011-12-09. Future rates must not be used for conversion.
- The preliminary exact-duplicate statistic is 34,335 extra copies beyond the first occurrence. R1 confirmed that count.
- The workbook contains 4,382 blank descriptions. No treatment decision is made in Phase 1 because the assessment does not prescribe one.

## Phase 3 warehouse decisions

Read-only checks after the first commit found 13 known customers with more than one raw country. MySQL counted 5,305 exact stock codes but only 5,132 after LOWER. Both M/m and 85099B/85099b are present. There were 355 products without a usable title under the nonblank rule. Their facts remain searchable.

- R1 uses sheet and Excel row as a stable address for this fixed workbook. The source workbook remains the raw audit copy. Integer surrogate keys are regenerated deterministically for each full snapshot. Use business keys when comparing different workbooks.
- R2 through R5 retain the existing classifications. The R5 exclusions are 6,014 free samples excluded from revenue and five prices rejected. Rule counts can overlap. The run log rejection total includes duplicate copies.
- R3 and R8 keep country on each invoice line. For the customer summary, take the latest transaction timestamp, then descending source sheet and numeric row for ties. Preserve both Unknown mappings separately by raw country.
- R4 uses trimmed case-insensitive lookup only for classification. The MySQL database default utf8mb4_unicode_ci would combine codes. The table collation utf8mb4_0900_bin preserves case and trailing spaces. The retained data includes case variants of 85099B and one code with surrounding whitespace. M and m have separate reference reasons.
- R6 and R7 use exact sums for SQL comparisons. Dates use the workbook clock and a continuous inclusive calendar, including non-trading days. YYYYMMDD keys keep date ranges sortable. ISO weekday 1 is Monday and 6–7 are weekends.
- The fixed history fits a full refresh. Check schema ownership and create missing tables before extraction to log even an input failure. Only the refresh transaction changes warehouse rows. A failed connection or schema bootstrap can only be reported locally. Database success means the snapshot committed. Local files are published separately afterward.
