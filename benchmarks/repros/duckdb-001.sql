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
