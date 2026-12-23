-- Run in .build/query-tests after generating the page_bounds fixtures.
-- All altered files have a false page maximum. The footer remains correct.
SET threads=1;
SELECT 'original' AS fixture,
       count(*) FILTER (WHERE s>'m') AS decoded
FROM read_parquet('probe-proof.parquet');
SELECT 'no column orders' AS fixture, count(*) AS pushed
FROM read_parquet('disable-proof-absent-orders.parquet') WHERE s>'m';
SELECT 'no null count' AS fixture, count(*) AS pushed
FROM read_parquet('disable-proof-no-null-count.parquet') WHERE s>'m';
SELECT 'reversed min max' AS fixture, count(*) AS pushed
FROM read_parquet('disable-proof-bad-min.parquet') WHERE s>'m';
SELECT 'inexact minimum' AS fixture, count(*) AS pushed
FROM read_parquet('disable-proof-inexact-min.parquet') WHERE s>'m';
SELECT 'inexact maximum' AS fixture, count(*) AS pushed
FROM read_parquet('disable-proof-inexact-max.parquet') WHERE s>'m';
SELECT 'obsolete maximum' AS fixture, count(*) AS pushed
FROM read_parquet('disable-proof-obsolete.parquet') WHERE s>'m';
CREATE TEMP TABLE decoded AS SELECT filename,s
FROM read_parquet('disable-proof-*.parquet', filename=true);
SELECT filename, count(*) AS rows, count(*) FILTER (WHERE s>'m') AS matched
FROM decoded GROUP BY filename ORDER BY filename;
