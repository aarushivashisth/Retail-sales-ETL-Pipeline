# Instructions for Future Work

- Follow the original assessment in `Data_Engineering_Assessment_Junior.pdf` as the authoritative requirement source.
- Implement only the phase the user has approved.
- Never modify original datasets or the assessment PDF.
- Never silently drop records. Record every rejection or correction.
- Apply all eight cleaning rules in the specified order: R1 exact duplicates, R2 cancellations and negative-quantity non-cancellations, R3 missing customer IDs, R4 non-product codes, R5 unusual prices, R6 line totals, R7 historical FX, and R8 country and region mapping.
- Distinguish cancellation invoices from negative-quantity stock write-offs.
- Never use a future exchange rate. For missing dates, use the most recent rate before the invoice date and store the rate date.
- Use `Decimal` for monetary calculations. Store monetary values as MySQL `DECIMAL`.
- Never expose credentials in code, logs, reports, or terminal output.
- Keep code simple, modular, readable, and easy to explain.
- Avoid unnecessary technologies.
- Document every ambiguous decision in `ASSUMPTIONS.md`.
- Never fabricate results or test outputs.
- Update professional and learning documentation after every phase.
- Verify functionality before claiming completion.
- Never automatically stage, commit, or push code.


## Verification after Phase 5

- Keep default pytest discovery offline. Run `python -m tests.verify_api` separately on a populated assessment database.
- Scope full-load and API evidence to the tested snapshot. Verify GitHub Actions for the submitted commit before reporting remote success.
