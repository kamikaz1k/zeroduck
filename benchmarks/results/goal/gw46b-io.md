### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Hits regions | DuckDB | 12.08 | 69.5 | 0.00 | 0 | 0/12 |
| Hits regions | gate-gather | 5.98 | 35.5 | 0.00 | 0 | 0/12 |
| Hits regions | gate-wide | 5.80 | 37.0 | 0.00 | 0 | 0/12 |
| Hits regions | gate-keys | 5.53 | 36.6 | 0.00 | 0 | 0/12 |
| Q8 grouped count | DuckDB | 43.28 | 238.6 | 0.00 | 0 | 0/12 |
| Q8 grouped count | gate-gather | 3.98 | 24.8 | 0.00 | 0 | 0/12 |
| Q8 grouped count | gate-wide | 4.17 | 24.8 | 0.00 | 0 | 0/12 |
| Q8 grouped count | gate-keys | 3.82 | 24.1 | 0.00 | 0 | 0/12 |
| report-Q9-100 | DuckDB | 633.36 | 4842.2 | 0.00 | 0 | 0/12 |
| report-Q9-100 | gate-gather | 407.80 | 2879.4 | 0.00 | 0 | 0/12 |
| report-Q9-100 | gate-wide | 397.98 | 2824.9 | 0.00 | 0 | 0/12 |
| report-Q9-100 | gate-keys | 373.36 | 2630.7 | 0.00 | 0 | 0/12 |
| report-Q15-100 | DuckDB | 1002.64 | 7714.0 | 0.00 | 0 | 1/12 |
| report-Q15-100 | gate-gather | 668.92 | 4961.3 | 0.00 | 0 | 0/12 |
| report-Q15-100 | gate-wide | 570.69 | 4290.4 | 0.00 | 0 | 1/12 |
| report-Q15-100 | gate-keys | 622.55 | 4675.0 | 0.00 | 0 | 1/12 |
| report-Q14-100 | DuckDB | 1891.06 | 14588.1 | 19.57 | 0 | 12/12 |
| report-Q14-100 | gate-gather | 879.28 | 6596.1 | 0.00 | 0 | 3/12 |
| report-Q14-100 | gate-wide | 1079.18 | 8137.5 | 0.00 | 0 | 3/12 |
| report-Q14-100 | gate-keys | 808.95 | 6125.9 | 0.00 | 0 | 3/12 |
| report-Q11-100 | DuckDB | 196.35 | 1344.6 | 0.00 | 0 | 1/12 |
| report-Q11-100 | gate-gather | 106.57 | 731.8 | 0.00 | 0 | 0/12 |
| report-Q11-100 | gate-wide | 101.59 | 670.6 | 0.00 | 0 | 0/12 |
| report-Q11-100 | gate-keys | 116.47 | 865.3 | 0.00 | 0 | 0/12 |
| report-Q9-8 | DuckDB | 49.83 | 303.6 | 0.00 | 0 | 0/12 |
| report-Q9-8 | gate-gather | 45.59 | 251.4 | 0.00 | 0 | 0/12 |
| report-Q9-8 | gate-wide | 41.31 | 233.9 | 0.00 | 0 | 0/12 |
| report-Q9-8 | gate-keys | 47.52 | 257.2 | 0.00 | 0 | 0/12 |
| report-Q15-8 | DuckDB | 110.32 | 746.7 | 0.00 | 0 | 0/12 |
| report-Q15-8 | gate-gather | 102.22 | 612.5 | 0.00 | 0 | 0/12 |
| report-Q15-8 | gate-wide | 95.12 | 579.3 | 0.00 | 0 | 0/12 |
| report-Q15-8 | gate-keys | 87.59 | 486.2 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 431.32 | 2653.8 | 0.00 | 0 | 1/12 |
| report-Q14-8 | gate-gather | 281.13 | 1849.6 | 0.00 | 0 | 0/12 |
| report-Q14-8 | gate-wide | 304.62 | 1775.6 | 0.00 | 0 | 0/12 |
| report-Q14-8 | gate-keys | 273.89 | 1444.4 | 0.00 | 0 | 0/12 |
| report-Q11-8 | DuckDB | 25.88 | 109.1 | 0.00 | 0 | 0/12 |
| report-Q11-8 | gate-gather | 16.36 | 72.3 | 0.00 | 0 | 0/12 |
| report-Q11-8 | gate-wide | 17.06 | 78.9 | 0.00 | 0 | 0/12 |
| report-Q11-8 | gate-keys | 16.79 | 79.4 | 0.00 | 0 | 0/12 |
| composite-one | DuckDB | 62.42 | 370.8 | 0.00 | 0 | 0/12 |
| composite-one | gate-gather | 195.88 | 1442.0 | 0.00 | 0 | 0/12 |
| composite-one | gate-wide | 85.26 | 525.2 | 0.00 | 0 | 0/12 |
| composite-one | gate-keys | 211.15 | 1614.9 | 0.00 | 0 | 0/12 |
| composite-hot | DuckDB | 11.21 | 57.8 | 0.00 | 0 | 0/12 |
| composite-hot | gate-gather | 10.31 | 58.9 | 0.00 | 0 | 0/12 |
| composite-hot | gate-wide | 10.15 | 54.3 | 0.00 | 0 | 0/12 |
| composite-hot | gate-keys | 10.30 | 58.1 | 0.00 | 0 | 0/12 |
| composite-sparse | DuckDB | 10.40 | 48.4 | 0.00 | 0 | 0/12 |
| composite-sparse | gate-gather | 10.28 | 56.7 | 0.00 | 0 | 0/12 |
| composite-sparse | gate-wide | 22.47 | 142.3 | 0.00 | 0 | 0/12 |
| composite-sparse | gate-keys | 18.55 | 111.2 | 0.00 | 0 | 0/12 |
| composite-wide | DuckDB | 22.73 | 139.4 | 0.00 | 0 | 0/12 |
| composite-wide | gate-gather | 38.18 | 235.7 | 0.00 | 0 | 0/12 |
| composite-wide | gate-wide | 33.51 | 203.0 | 0.00 | 0 | 0/12 |
| composite-wide | gate-keys | 39.42 | 242.2 | 0.00 | 0 | 0/12 |
| distinct-one | DuckDB | 35.09 | 238.7 | 0.00 | 0 | 0/12 |
| distinct-one | gate-gather | 28.80 | 171.9 | 0.00 | 0 | 0/12 |
| distinct-one | gate-wide | 29.53 | 181.0 | 0.00 | 0 | 0/12 |
| distinct-one | gate-keys | 29.45 | 180.9 | 0.00 | 0 | 0/12 |
| distinct-sparse | DuckDB | 7.96 | 38.6 | 0.00 | 0 | 0/12 |
| distinct-sparse | gate-gather | 7.08 | 38.7 | 0.00 | 0 | 0/12 |
| distinct-sparse | gate-wide | 6.98 | 39.9 | 0.00 | 0 | 0/12 |
| distinct-sparse | gate-keys | 7.12 | 39.3 | 0.00 | 0 | 0/12 |
| distinct-hot | DuckDB | 31.52 | 196.0 | 0.00 | 0 | 0/12 |
| distinct-hot | gate-gather | 16.02 | 81.8 | 0.00 | 0 | 0/12 |
| distinct-hot | gate-wide | 15.52 | 85.1 | 0.00 | 0 | 0/12 |
| distinct-hot | gate-keys | 14.85 | 75.6 | 0.00 | 0 | 0/12 |
| distinct-wide | DuckDB | 24.91 | 158.6 | 0.00 | 0 | 0/12 |
| distinct-wide | gate-gather | 19.81 | 132.3 | 0.00 | 0 | 0/12 |
| distinct-wide | gate-wide | 20.33 | 134.0 | 0.00 | 0 | 0/12 |
| distinct-wide | gate-keys | 18.27 | 120.6 | 0.00 | 0 | 0/12 |
| pairs-shuffled | DuckDB | 40.70 | 281.7 | 0.00 | 0 | 0/12 |
| pairs-shuffled | gate-gather | 35.66 | 224.2 | 0.00 | 0 | 0/12 |
| pairs-shuffled | gate-wide | 32.74 | 192.3 | 0.00 | 0 | 0/12 |
| pairs-shuffled | gate-keys | 28.81 | 174.8 | 0.00 | 0 | 0/12 |

[gw46b](gw46b-stats.csv)
