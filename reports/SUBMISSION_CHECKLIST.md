# Submission checklist

Repository target [aarushivashisth/Retail-sales-ETL-Pipeline](https://github.com/aarushivashisth/Retail-sales-ETL-Pipeline)

## Local review

- [x] [Assessment mapping](ASSESSMENT_COMPLIANCE.md) covers both sheets, three local references, R1–R8, row audit, star schema and five GET routes.
- [x] [README](../README.md) covers Python, MySQL creation, environment, ETL, API and curl. [Assumptions](../ASSUMPTIONS.md), [results](../RESULTS.md), [CREATE TABLE SQL](../sql/schema.sql), [requirements](../requirements.txt) and [unit tests](../tests/test_pipeline.py) are present.
- [x] [Two full loads](DATABASE_VALIDATION.md) matched compared measures. Phase 5 left the warehouse unchanged.
- [x] [Local tests](../docs/TESTING.md) passed 44 twice, including a copy without private inputs. One dependency warning per run.
- [x] Connection and live MySQL API reconciliation passed again. [Earlier request log](API_VERIFICATION.md) is snapshot-specific.
- [x] Git paths and ignore rules reviewed. Keep local inputs, PDF, .env, environment, generated details, caches and logs private.
- [x] Professional notes, [AI disclosure](../docs/AI_USAGE.md) and [learning notes](../learning) updated.
- [x] [Offline workflow](../.github/workflows/ci.yml) prepared for main pushes, main pull requests and manual runs.

## Owner actions

- [ ] Review `git status --short --untracked-files=all`, `git diff --check`, `git diff` and the three new files. After staging intended files, review `git diff --cached` before committing and pushing.
- [ ] **Remote CI pending.** Open [Actions](https://github.com/aarushivashisth/Retail-sales-ETL-Pipeline/actions), choose **Offline tests** and match the run to the submitted commit. Inspect the test step and confirm success. If needed choose **Run workflow** on main. Investigate any failure before claiming success.
- [ ] Check the submitted revision is accessible to the reviewer and contains the workflow and reports. Share the repository URL through the required submission channel. Reviewers need authorized local input files.
