-- Independent check using DuckDB on the release timing CSVs. Run at the
-- repository root. A list pass and a single-query pair use different units.
WITH timings AS (
    SELECT split_part(filename, '/', -3) AS vm,
           split_part(parse_filename(filename), '-', 1) AS panel,
           contains(filename, '-lists-') AS is_list,
           filename, "round" AS trial, "case" AS name, engine, us
    FROM read_csv('benchmarks/results/hosted-arm64/*/release/*.csv', filename = true)
    WHERE "round" > 0
), paired AS (
    SELECT vm, panel, is_list, filename, trial,
           CASE WHEN is_list THEN 'pass' ELSE name END AS unit,
           sum(us) FILTER (engine = 'sql') AS z,
           sum(us) FILTER (engine = 'duck') AS d
    FROM timings
    GROUP BY ALL
), medians AS (
    SELECT panel, unit, is_list, count(*) AS timed,
           median(z) AS z, median(d) AS d, median(d / z) AS speedup
    FROM paired
    GROUP BY ALL
)
SELECT panel, is_list, sum(timed) AS observations,
       sum(z) / 1000 AS zeroduck_ms, sum(d) / 1000 AS duckdb_ms,
       IF(is_list, NULL, sum(d) / sum(z)) AS summed,
       IF(is_list, NULL, geomean(speedup)) AS geometric,
       IF(is_list, max(speedup), NULL) AS median_pass,
       IF(is_list, NULL, countif(speedup > 1)) AS faster,
       IF(is_list, NULL, countif(speedup >= 2)) AS doubled
FROM medians
GROUP BY panel, is_list
ORDER BY panel, is_list;
