# Interview Preparation for Completed Phase 1

## What does this project do?

It is a planned retail data pipeline assessment. Phase 1 sets up the project and measures the raw workbook and reference files. Later approved phases will clean the data, load MySQL, and provide a small FastAPI service.

## What is ETL?

ETL means Extract, Transform, Load. Extract reads source files, Transform applies rules and records data-quality decisions, and Load stores the prepared result in a database.

## Why are there two workbook sheets?

The assessment provides two financial-year sheets that together represent the transaction history. Phase 1 reads both and combines them in memory for exploration. It does not alter the workbook.

## Why use pandas?

Pandas reads Excel and CSV tables into DataFrames. I used it to inspect columns and types, count missing values and duplicates, compare reference values, and calculate date ranges.

## How do you tell cancellation lines from stock write-offs?

The assessment defines an invoice number beginning with `C` as a cancellation. A negative quantity on another invoice is counted separately. Negative quantity alone does not mean cancellation.

## How does the script match non-product codes?

It removes surrounding whitespace and case-folds the source stock codes and listed codes. That lets values like `post` and `POST` match.

## Does exploration change any source records?

No. It reads source data into memory and writes a separate Markdown report. It does not clean, reject, deduplicate, or save transformed rows.

## Why keep recruiter data out of Git?

The repository is public and permission to redistribute the workbook and supplied CSVs is unknown. `.gitignore` keeps local copies out of accidental commits. The README tells reviewers where to place their authorized files.

## Why use a virtual environment?

It keeps this project's package versions isolated from other Python projects. I invoke its Python executable directly so PowerShell activation policy is not needed.

## Why SQLAlchemy and PyMySQL?

SQLAlchemy builds the connection engine and safely formats the URL with `URL.create()`. PyMySQL is the Python driver that communicates with the MySQL server.

## How are database credentials handled?

The student copies `.env.example` to ignored `.env` and fills credentials locally. `python-dotenv` loads those values. The connection module does not display the password.

## What does the database check do?

It runs `SELECT 1` to confirm a query works and `SELECT DATABASE()` to identify the selected database. It does not create or alter tables.

## What is still planned?

The eight ordered cleaning rules, idempotent MySQL loading, the star schema, FastAPI endpoints, automated tests, ETL logging, data validation, and CI are later-phase work and are not claimed as completed.
