"""Reusable SQLAlchemy connection helpers for the existing MySQL database."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine, text
from sqlalchemy.engine import Engine


PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")


def create_database_engine() -> Engine:
    """Build a MySQL engine from environment variables without logging secrets."""
    required = ("DB_HOST", "DB_PORT", "DB_NAME", "DB_USER")
    missing = [name for name in required if not os.getenv(name)]
    if missing:
        raise RuntimeError(
            "Database configuration is incomplete. Set these values in .env: "
            + ", ".join(missing)
        )

    database_url = URL.create(
        drivername="mysql+pymysql",
        username=os.environ["DB_USER"],
        password=os.getenv("DB_PASSWORD", ""),
        host=os.environ["DB_HOST"],
        port=int(os.environ["DB_PORT"]),
        database=os.environ["DB_NAME"],
        query={"charset": "utf8mb4"},
    )
    return create_engine(database_url, pool_pre_ping=True)


def test_database_connection() -> tuple[int, str | None]:
    """Run read-only connection checks and return the result and current DB name."""
    engine = create_database_engine()
    try:
        with engine.connect() as connection:
            check_value = connection.execute(text("SELECT 1")).scalar_one()
            database_name = connection.execute(text("SELECT DATABASE()")).scalar_one_or_none()
            return int(check_value), database_name
    finally:
        engine.dispose()


def main() -> None:
    try:
        check_value, database_name = test_database_connection()
    except Exception as error:
        # Driver exception text may contain connection details, so keep output generic.
        print(f"Database connection failed ({type(error).__name__}). Check .env and MySQL status.")
        raise SystemExit(1) from None
    print(f"SELECT 1 returned {check_value}; current database is {database_name!r}.")


if __name__ == "__main__":
    main()
