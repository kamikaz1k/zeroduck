-- DuckDB 2.0.1 CLI, new in-memory database. Run from the Census directory
-- containing data/0038.parquet through data/0045.parquet. See DUCKDB-INDEXES.md.
-- Override with SET VARIABLE probe_key = 6975 before reading this file.
SET VARIABLE probe_key = coalesce(getvariable('probe_key'), 10001)::INTEGER;
SET threads = 4;

CREATE TEMP VIEW raw_blocks AS
SELECT filename, file_row_group_number AS rg, feature_id, value_count
FROM read_parquet(['data/003[89].parquet', 'data/004[0-5].parquet']);

-- This table is valid only for these eight immutable input files. DISTINCT is
-- essential. Otherwise the join can multiply the rows used by COUNT and SUM.
CREATE TEMP TABLE postings AS
SELECT DISTINCT feature_id, filename, rg FROM raw_blocks;
CREATE INDEX posting_id ON postings(feature_id);

CREATE TEMP VIEW with_lookup AS
SELECT b.* FROM raw_blocks b JOIN postings p
  ON b.rg = p.rg AND b.filename = p.filename AND b.feature_id = p.feature_id;

SELECT count(*) AS entries, count(DISTINCT filename) AS files,
       count(DISTINCT (filename, rg)) AS row_groups FROM postings;
SELECT filename, list(rg ORDER BY rg) AS expected_groups
FROM postings WHERE feature_id = getvariable('probe_key')
GROUP BY filename ORDER BY filename;

-- Exact control. Assemble one branch per matching file using only the fixed
-- study inputs. Escape paths as literals. Empty input must yield (0, NULL).
SET VARIABLE selected = (
  WITH candidates AS (
    SELECT filename, string_agg(rg::VARCHAR, ',' ORDER BY rg) AS hits
    FROM postings WHERE feature_id = getvariable('probe_key') GROUP BY filename
  )
  SELECT coalesce(string_agg(
    format('SELECT feature_id, value_count FROM read_parquet(''{}'') WHERE file_row_group_number IN ({})',
           replace(filename, '''', ''''''), hits),
    ' UNION ALL ' ORDER BY filename),
    'SELECT NULL::INTEGER feature_id, NULL::INTEGER value_count WHERE false')
  FROM candidates
);

-- In each JSON profile, sum row_groups_scanned for READ_PARQUET operators.
-- Native scans of the postings table are counted separately.
SET threads = 1;
SET enable_profiling = 'json';
SET tracked_metrics = ['operator.type', 'operator.extra_info',
                       'operator.row_groups_scanned', 'operator.total_row_groups_to_scan'];

SELECT 'scan' AS route, count(*) AS n, sum(value_count) AS total
FROM raw_blocks WHERE feature_id = getvariable('probe_key');

SELECT 'view' AS route, count(*) AS n, sum(value_count) AS total
FROM with_lookup WHERE feature_id = getvariable('probe_key');

SELECT 'exact' AS route, count(*) AS n, sum(value_count) AS total
FROM query(getvariable('selected')) WHERE feature_id = getvariable('probe_key');

RESET enable_profiling;
