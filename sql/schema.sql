CREATE TABLE IF NOT EXISTS dim_customer (
 customer_key INT PRIMARY KEY,
 customer_id INT NOT NULL UNIQUE,
 is_placeholder BOOLEAN NOT NULL,
 CHECK (is_placeholder = (customer_id = -1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin COMMENT='retail_sales_etl_v1';

CREATE TABLE IF NOT EXISTS dim_product (
 product_key INT PRIMARY KEY,
 stock_code VARCHAR(64) NOT NULL UNIQUE,
 canonical_description VARCHAR(255) NOT NULL,
 is_non_product BOOLEAN NOT NULL,
 non_product_reason VARCHAR(255)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin COMMENT='retail_sales_etl_v1';

CREATE TABLE IF NOT EXISTS dim_country (
 country_key INT PRIMARY KEY,
 country_raw VARCHAR(100) NOT NULL UNIQUE,
 country_name VARCHAR(100) NOT NULL,
 region VARCHAR(100) NOT NULL,
 INDEX (region)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin COMMENT='retail_sales_etl_v1';

CREATE TABLE IF NOT EXISTS dim_date (
 date_key INT PRIMARY KEY,
 calendar_date DATE NOT NULL UNIQUE,
 day_number TINYINT NOT NULL,
 month_number TINYINT NOT NULL,
 month_name VARCHAR(12) NOT NULL,
 quarter_number TINYINT NOT NULL,
 year_number SMALLINT NOT NULL,
 year_month_label CHAR(7) NOT NULL,
 day_of_week TINYINT NOT NULL,
 is_weekend BOOLEAN NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin COMMENT='retail_sales_etl_v1';

CREATE TABLE IF NOT EXISTS etl_run_log (
 run_id CHAR(32) PRIMARY KEY,
 started_at DATETIME(6) NOT NULL,
 ended_at DATETIME(6),
 duration_seconds DECIMAL(12,3),
 load_seconds DECIMAL(12,3),
 status ENUM('RUNNING','SUCCESS','FAILED') NOT NULL,
 raw_count INT,
 duplicate_count INT,
 rejected_count INT,
 fact_count INT,
 event_count INT,
 error_summary VARCHAR(255),
 validation_json JSON,
 INDEX (status,started_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin COMMENT='retail_sales_etl_v1';

CREATE TABLE IF NOT EXISTS data_quality_issue (
 issue_key INT PRIMARY KEY,
 source_id VARCHAR(64) NOT NULL,
 source_sheet VARCHAR(31) NOT NULL,
 excel_row INT NOT NULL,
 invoice_number VARCHAR(32) NOT NULL,
 stock_code VARCHAR(64) NOT NULL,
 rule_number CHAR(2) NOT NULL,
 issue_type VARCHAR(64) NOT NULL,
 classification VARCHAR(32) NOT NULL,
 reason VARCHAR(255) NOT NULL,
 action_taken VARCHAR(255) NOT NULL,
 original_value TEXT NOT NULL,
 corrected_value TEXT,
 UNIQUE (source_id,rule_number,issue_type),
 INDEX (rule_number)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin COMMENT='retail_sales_etl_v1';

CREATE TABLE IF NOT EXISTS fact_invoice_line (
 fact_key INT PRIMARY KEY,
 source_id VARCHAR(64) NOT NULL UNIQUE,
 source_sheet VARCHAR(31) NOT NULL,
 excel_row INT NOT NULL,
 invoice_number VARCHAR(32) NOT NULL,
 customer_key INT NOT NULL,
 product_key INT NOT NULL,
 country_key INT NOT NULL,
 date_key INT NOT NULL,
 invoice_timestamp DATETIME(6) NOT NULL,
 original_description VARCHAR(255),
 quantity INT NOT NULL,
 unit_gbp DECIMAL(16,4) NOT NULL,
 gross_gbp DECIMAL(20,4) NOT NULL,
 fx_rate DECIMAL(12,6) NOT NULL,
 fx_rate_date DATE NOT NULL,
 gross_usd DECIMAL(28,10) NOT NULL,
 is_cancellation BOOLEAN NOT NULL,
 is_stock_writeoff BOOLEAN NOT NULL,
 is_placeholder_customer BOOLEAN NOT NULL,
 is_non_product BOOLEAN NOT NULL,
 is_free_sample BOOLEAN NOT NULL,
 sales_eligible BOOLEAN NOT NULL,
 product_eligible BOOLEAN NOT NULL,
 INDEX (customer_key,invoice_timestamp),
 INDEX (country_key,date_key),
 INDEX (date_key,product_key),
 INDEX (product_key),
 INDEX (invoice_number),
 FOREIGN KEY (customer_key) REFERENCES dim_customer(customer_key),
 FOREIGN KEY (country_key) REFERENCES dim_country(country_key),
 FOREIGN KEY (product_key) REFERENCES dim_product(product_key),
 FOREIGN KEY (date_key) REFERENCES dim_date(date_key)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin COMMENT='retail_sales_etl_v1';
