# Phase 4 API verification

Verified against the existing retail_sales_db snapshot from Phase 3 run `3a0365e9dbaf4b259d6f47cddbeaab6f`. No warehouse refresh or writes. The connection helper returned 1 for SELECT 1.

## How to reproduce

Run from the repository root in PowerShell.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m tests.verify_api
```

The offline suite passed 42 tests in 4.43 seconds including the original 21. Starlette emitted one deprecation warning about the AnyIO BlockingPortal alias. API tests override the connection with synthetic SQLite tables and simulate failures for HTTP 503 and 500. They do not measure MySQL performance or exact MySQL decimal behavior.

The second command runs [independent checks](../tests/verify_api.py) using TestClient with real MySQL. Customer and monthly comparisons recomputed money from quantity, unit price and rate, filtered write-offs and zero prices directly and used calendar dates or timestamps. Customer geography was checked against the last row in ascending source order within timestamp. The March ranking, December amounts, eight event counts and both audit totals matched [Phase 3 SQL validation](DATABASE_VALIDATION.md).

## Problems and limits

The sandbox could not access the base Python executable. Running the existing virtual environment with access to that installation worked. In the first offline run HTTPX replaced embedded dates when given a separate region parameter. Keeping all parameters in one query string fixed the test.

Times below are single in-process observations including database work. No network load test, browser rendering or real database outage was attempted. The documentation checks fetched both HTML pages and checked their schema link and the five OpenAPI paths. Reference comparisons assume this assessment dataset.

## Live request log

### GET `/health`

HTTP 200 in 0.012 s

```json
{
  "status": "ok",
  "database": "connected"
}
```

### GET `/docs`

HTTP 200 in 0.002 s

### GET `/redoc`

HTTP 200 in 0.002 s

### GET `/openapi.json`

HTTP 200 in 0.013 s

### GET `/customers/12370/summary`

HTTP 200 in 0.033 s

```json
{
  "customer_id": 12370,
  "country": "Cyprus",
  "region": "Southern Europe",
  "first_order_date": "2010-02-09",
  "last_order_date": "2011-10-19",
  "invoice_count": 7,
  "total_spend_gbp": "4316.56",
  "total_spend_usd": "6821.98"
}
```

Independent totals and latest geography matched across [('Austria', 'Western Europe'), ('Cyprus', 'Southern Europe')]

### GET `/products/top?month=2011-03&limit=5`

HTTP 200 in 0.476 s

```json
[
  {
    "stock_code": "22423",
    "description": "REGENCY CAKESTAND 3 TIER",
    "revenue_usd": "27178.96"
  },
  {
    "stock_code": "85099B",
    "description": "JUMBO BAG RED RETROSPOT",
    "revenue_usd": "16316.73"
  },
  {
    "stock_code": "47566",
    "description": "PARTY BUNTING",
    "revenue_usd": "14675.35"
  },
  {
    "stock_code": "85099F",
    "description": "JUMBO BAG STRAWBERRY",
    "revenue_usd": "9431.88"
  },
  {
    "stock_code": "85123A",
    "description": "WHITE HANGING HEART T-LIGHT HOLDER",
    "revenue_usd": "8958.84"
  }
]
```

### GET `/kpis/monthly?start=2010-12&end=2010-12`

HTTP 200 in 0.434 s

```json
[
  {
    "month": "2010-12",
    "invoice_count": 1885,
    "units_sold": 341554,
    "revenue_gbp": "746723.61",
    "revenue_usd": "1169989.72"
  }
]
```

### GET `/kpis/monthly?start=2010-12&end=2011-01`

HTTP 200 in 0.584 s

```json
[
  {
    "month": "2010-12",
    "invoice_count": 1885,
    "units_sold": 341554,
    "revenue_gbp": "746723.61",
    "revenue_usd": "1169989.72"
  },
  {
    "month": "2011-01",
    "invoice_count": 1346,
    "units_sold": 306958,
    "revenue_gbp": "558448.56",
    "revenue_usd": "880453.66"
  }
]
```

Both months matched independent SQL on all five fields.

### GET `/kpis/monthly?start=2010-12&end=2011-01&region=Western%20Europe`

HTTP 200 in 0.080 s

```json
[
  {
    "month": "2010-12",
    "invoice_count": 79,
    "units_sold": 20790,
    "revenue_gbp": "36259.15",
    "revenue_usd": "56556.21"
  },
  {
    "month": "2011-01",
    "invoice_count": 93,
    "units_sold": 42044,
    "revenue_gbp": "65920.94",
    "revenue_usd": "104424.04"
  }
]
```

Both months matched independent SQL on all five fields.

### GET `/data-quality/summary`

HTTP 200 in 1.333 s

```json
{
  "by_rule": {
    "R1": 34335,
    "R2": 22497,
    "R3": 235151,
    "R4": 5674,
    "R5": 6019,
    "R6": 0,
    "R7": 133419,
    "R8": 19247
  },
  "total_events": 456342,
  "affected_source_rows": 436208
}
```

### GET `/customers/99999999/summary`

HTTP 404 in 0.007 s

```json
{
  "detail": "Customer not found"
}
```

### GET `/customers/-1/summary`

HTTP 404 in 0.004 s

```json
{
  "detail": "Customer not found"
}
```

### GET `/products/top?month=2011-13`

HTTP 422 in 0.004 s

```json
{
  "detail": [
    {
      "type": "string_pattern_mismatch",
      "loc": [
        "query",
        "month"
      ],
      "msg": "String should match pattern '^[0-9]{4}-(0[1-9]|1[0-2])$'",
      "input": "2011-13",
      "ctx": {
        "pattern": "^[0-9]{4}-(0[1-9]|1[0-2])$"
      }
    }
  ]
}
```

### GET `/products/top?month=2011-03&limit=0`

HTTP 422 in 0.004 s

```json
{
  "detail": [
    {
      "type": "greater_than_equal",
      "loc": [
        "query",
        "limit"
      ],
      "msg": "Input should be greater than or equal to 1",
      "input": "0",
      "ctx": {
        "ge": 1
      }
    }
  ]
}
```

### GET `/kpis/monthly?start=2010-12&end=2010-11`

HTTP 422 in 0.004 s

```json
{
  "detail": "Start must not follow end"
}
```

### GET `/customers/bad/summary`

HTTP 422 in 0.005 s

```json
{
  "detail": [
    {
      "type": "int_parsing",
      "loc": [
        "path",
        "customer_id"
      ],
      "msg": "Input should be a valid integer, unable to parse string as an integer",
      "input": "bad"
    }
  ]
}
```

### GET `/products/top?month=2026-01`

HTTP 200 in 0.007 s

```json
[]
```

### GET `/kpis/monthly?start=2010-12&end=2010-12&region=NoMatch`

HTTP 200 in 0.009 s

```json
[]
```

All snapshot comparisons and status checks passed.
