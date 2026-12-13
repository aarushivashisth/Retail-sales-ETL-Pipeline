# Development Journal

## Phase 1 session (completed)

### Completed

- Inspected the repository and confirmed it was initialized on `main` with no commits yet.
- Verified the remote URL is `https://github.com/aarushivashisth/Retail-sales-ETL-Pipeline.git` for fetch and push.
- Verified the original workbook and all three reference CSVs exist in the requested folders.
- Read all three pages of `Data_Engineering_Assessment_Junior.pdf` using the installed `pypdf` package. It requires the two sheets `Year 2009-2010` and `Year 2010-2011`, eight cleaning rules, a MySQL model, API endpoints, and result numbers.
- Created `.venv` with Python 3.10.0 and installed pinned packages from `requirements.txt`.
- Verified imports and recorded installed versions: pandas 2.2.3, openpyxl 3.1.5, SQLAlchemy 2.0.36, PyMySQL 1.1.1, FastAPI 0.115.6, uvicorn 0.34.0, python-dotenv 1.0.1, pytest 8.3.4, and httpx 0.28.1.
- Created the initial folders, package markers, `.gitignore`, environment template, database connection helper, and read-only exploration script.
- Created the root documentation, architecture/data/testing/AI notes, and personal learning notes.
- Ran the exploration successfully across 1,067,371 rows and generated `reports/DATA_EXPLORATION.md`.
- Verified all four source files exist, confirmed the expected workbook sheet names, inspected CSV headers, and confirmed Git ignores the PDF, raw workbook, all reference CSVs, `.env`, and `.venv`.
- During initial setup, the connection check was deferred because `.env` did not yet exist.

### Commands actually executed

```powershell
git status --short --branch
git remote -v
Get-ChildItem data\raw,data\reference -File
Get-Content data\reference\country_region.csv -TotalCount 5
Get-Content data\reference\fx_rates_gbp_usd.csv -TotalCount 5
Get-Content data\reference\non_product_codes.csv -TotalCount 5
& 'C:\Users\Hp\AppData\Local\Programs\Python\Python310\python.exe' --version
& 'C:\Users\Hp\AppData\Local\Programs\Python\Python310\python.exe' -m venv .venv
& '.\.venv\Scripts\python.exe' -m pip install -r requirements.txt
& '.\.venv\Scripts\python.exe' -m pipeline.explore
& '.\.venv\Scripts\python.exe' -c "import api.database; print('api.database import: OK')"
git check-ignore -v .env .venv\Scripts\python.exe data\raw\online_retail_II.xlsx data\reference\country_region.csv data\reference\fx_rates_gbp_usd.csv data\reference\non_product_codes.csv Data_Engineering_Assessment_Junior.pdf
git remote get-url origin
```

The assessment PDF text was extracted from all three pages with `pypdf` through Python 3.10.

### Issues and resolution

- The shell's `python` command did not resolve. The Python 3.10 path was present in PATH but access to that executable was restricted in the sandbox. The already-installed Python executable was used after approval, then `.venv` was used for project commands.
- The first PDF extraction attempt hit a Windows console encoding error. Re-running with UTF-8 output succeeded and all three pages were read.
- A first shell attempt to run the virtual environment failed because the venv points to the restricted base interpreter. The approved elevated invocation is being used for execution.

### Decisions

- Pinned direct dependencies to versions known to support Python 3.10, for reproducible setup.
- Ignored both raw and reference input data because the GitHub repository is public and redistribution rights are unknown.
- Kept database credentials manual and used a generic error message to avoid printing driver details.

### Final Phase 1 verification

- The developer subsequently ran the manual MySQL check successfully and reported the following output.

  ```text
  SELECT 1 returned 1; current database is 'retail_sales_db'.
  ```

- The server responded and the selected database matched the expected name. This completed Phase 1 verification.
- The repository remains unstaged. No commit or push was performed.

### Later work, pending approval

Implement the ETL rules, data-quality logging, MySQL tables and loader, FastAPI endpoints, automated tests, validation, logging enhancement, and GitHub Actions CI.
