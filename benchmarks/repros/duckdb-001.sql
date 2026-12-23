-- Run in a fresh DuckDB session from the Apache parquet-testing/data directory.
SET threads = 1;
SELECT version();

-- COUNT(*) = COUNT(a), so applying IS NOT NULL should preserve all three fields.
SELECT 'unfiltered' AS test, count(*) AS n, sum(a) AS total, count(a) AS defined
FROM read_parquet('datapage_v1-snappy-compressed-checksum.parquet');

SELECT 'filtered' AS test, count(*) AS n, sum(a) AS total, count(a) AS defined
FROM read_parquet('datapage_v1-snappy-compressed-checksum.parquet')
WHERE a IS NOT NULL;

CREATE TEMP TABLE projected AS
SELECT a FROM read_parquet('datapage_v1-snappy-compressed-checksum.parquet');
SELECT 'materialized' AS test, count(*) AS n, sum(a) AS total, count(a) AS defined
FROM projected WHERE a IS NOT NULL;

SET disabled_optimizers = 'filter_pushdown';
SELECT 'pushdown disabled' AS test, count(*) AS n, sum(a) AS total, count(a) AS defined
FROM read_parquet('datapage_v1-snappy-compressed-checksum.parquet')
WHERE a IS NOT NULL;
RESET disabled_optimizers;

-- Narrow the discrepancy to the optional index while leaving filter pushdown on.
SELECT path_in_schema, page_id, num_rows, null_page, null_count
FROM parquet_page_index('datapage_v1-snappy-compressed-checksum.parquet')
WHERE path_in_schema = 'a' ORDER BY page_id;

SET parquet_use_page_index = false;
SELECT 'page index disabled' AS test, count(*) AS n, sum(a) AS total, count(a) AS defined
FROM read_parquet('datapage_v1-snappy-compressed-checksum.parquet')
WHERE a IS NOT NULL;
RESET parquet_use_page_index;
