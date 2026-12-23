### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q9-100 | v47 | 216.49 | 1452.0 | 0.00 | 0 | 0/12 |
| report-Q9-100 | DuckDB | 429.51 | 3298.2 | 0.00 | 0 | 0/12 |
| report-Q9-100 | active-cache | 243.34 | 1644.5 | 0.00 | 0 | 0/12 |
| report-Q9-100 | active-span | 220.13 | 1446.1 | 0.00 | 0 | 0/12 |
| report-Q11-100 | v47 | 59.95 | 425.6 | 0.00 | 0 | 0/12 |
| report-Q11-100 | DuckDB | 149.31 | 1136.2 | 0.00 | 0 | 1/12 |
| report-Q11-100 | active-cache | 63.51 | 450.6 | 0.00 | 0 | 0/12 |
| report-Q11-100 | active-span | 69.67 | 502.8 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v47 | 430.41 | 3157.7 | 0.00 | 0 | 0/12 |
| report-Q14-100 | DuckDB | 951.09 | 7352.9 | 4.77 | 0 | 9/12 |
| report-Q14-100 | active-cache | 428.26 | 3107.1 | 0.00 | 0 | 0/12 |
| report-Q14-100 | active-span | 437.09 | 3161.7 | 0.00 | 0 | 0/12 |
| report-Q9-8 | v47 | 26.63 | 133.1 | 0.00 | 0 | 0/12 |
| report-Q9-8 | DuckDB | 38.74 | 227.1 | 0.00 | 0 | 0/12 |
| report-Q9-8 | active-cache | 28.88 | 141.4 | 0.00 | 0 | 0/12 |
| report-Q9-8 | active-span | 27.00 | 132.8 | 0.00 | 0 | 0/12 |
| report-Q11-8 | v47 | 11.24 | 53.4 | 0.00 | 0 | 0/12 |
| report-Q11-8 | DuckDB | 15.77 | 81.9 | 0.00 | 0 | 0/12 |
| report-Q11-8 | active-cache | 10.78 | 53.1 | 0.00 | 0 | 0/12 |
| report-Q11-8 | active-span | 11.90 | 61.8 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v47 | 45.76 | 241.2 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 73.90 | 496.8 | 0.00 | 0 | 0/12 |
| report-Q14-8 | active-cache | 46.01 | 243.9 | 0.00 | 0 | 0/12 |
| report-Q14-8 | active-span | 44.32 | 228.0 | 0.00 | 0 | 0/12 |
| pairs-runs | v47 | 8.47 | 46.0 | 0.00 | 0 | 0/12 |
| pairs-runs | DuckDB | 17.94 | 118.2 | 0.00 | 0 | 0/12 |
| pairs-runs | active-cache | 7.87 | 45.0 | 0.00 | 0 | 0/12 |
| pairs-runs | active-span | 7.72 | 44.6 | 0.00 | 0 | 0/12 |
| pairs-shuffled | v47 | 20.94 | 121.5 | 0.00 | 0 | 0/12 |
| pairs-shuffled | DuckDB | 28.45 | 198.0 | 0.00 | 0 | 0/12 |
| pairs-shuffled | active-cache | 18.85 | 110.3 | 0.00 | 0 | 0/12 |
| pairs-shuffled | active-span | 18.75 | 109.2 | 0.00 | 0 | 0/12 |
| pairs-taxi | v47 | 166.29 | 1040.9 | 0.00 | 0 | 0/12 |
| pairs-taxi | DuckDB | 97.49 | 735.0 | 0.00 | 0 | 0/12 |
| pairs-taxi | active-cache | 82.06 | 533.2 | 0.00 | 0 | 0/12 |
| pairs-taxi | active-span | 90.31 | 605.3 | 0.00 | 0 | 0/12 |
| pairs-quantity | v47 | 621.56 | 4606.5 | 0.00 | 0 | 0/12 |
| pairs-quantity | DuckDB | 518.07 | 4073.3 | 0.00 | 0 | 0/12 |
| pairs-quantity | active-cache | 621.43 | 4638.7 | 0.00 | 0 | 0/12 |
| pairs-quantity | active-span | 584.17 | 4323.0 | 0.00 | 0 | 0/12 |
| pairs-regions | v47 | 20.72 | 98.0 | 0.00 | 0 | 0/12 |
| pairs-regions | DuckDB | 16.24 | 108.3 | 0.00 | 0 | 0/12 |
| pairs-regions | active-cache | 18.34 | 86.7 | 0.00 | 0 | 0/12 |
| pairs-regions | active-span | 18.25 | 86.7 | 0.00 | 0 | 0/12 |
| pairs-engine | v47 | 21.96 | 120.0 | 0.00 | 0 | 0/12 |
| pairs-engine | DuckDB | 37.55 | 239.2 | 0.00 | 0 | 0/12 |
| pairs-engine | active-cache | 19.80 | 110.8 | 0.00 | 0 | 0/12 |
| pairs-engine | active-span | 18.82 | 108.5 | 0.00 | 0 | 0/12 |
| pairs-counter | v47 | 17.06 | 90.8 | 0.00 | 0 | 0/12 |
| pairs-counter | DuckDB | 34.53 | 221.4 | 0.00 | 0 | 0/12 |
| pairs-counter | active-cache | 18.04 | 95.9 | 0.00 | 0 | 0/12 |
| pairs-counter | active-span | 17.84 | 93.4 | 0.00 | 0 | 0/12 |
| pairs-refresh | v47 | 25.81 | 147.1 | 0.00 | 0 | 0/12 |
| pairs-refresh | DuckDB | 37.41 | 235.0 | 0.00 | 0 | 0/12 |
| pairs-refresh | active-cache | 20.27 | 113.8 | 0.00 | 0 | 0/12 |
| pairs-refresh | active-span | 21.11 | 115.2 | 0.00 | 0 | 0/12 |
| distinct-wide | v47 | 11.16 | 66.3 | 0.00 | 0 | 0/12 |
| distinct-wide | DuckDB | 17.09 | 107.5 | 0.00 | 0 | 0/12 |
| distinct-wide | active-cache | 8.56 | 48.2 | 0.00 | 0 | 0/12 |
| distinct-wide | active-span | 8.32 | 46.9 | 0.00 | 0 | 0/12 |
| distinct-sparse | v47 | 5.88 | 33.5 | 0.00 | 0 | 0/12 |
| distinct-sparse | DuckDB | 6.49 | 31.8 | 0.00 | 0 | 0/12 |
| distinct-sparse | active-cache | 5.59 | 32.3 | 0.00 | 0 | 0/12 |
| distinct-sparse | active-span | 6.03 | 34.6 | 0.00 | 0 | 0/12 |
| distinct-hot | v47 | 9.43 | 54.5 | 0.00 | 0 | 0/12 |
| distinct-hot | DuckDB | 18.17 | 115.5 | 0.00 | 0 | 0/12 |
| distinct-hot | active-cache | 9.44 | 52.7 | 0.00 | 0 | 0/12 |
| distinct-hot | active-span | 9.32 | 53.8 | 0.00 | 0 | 0/12 |
| users8 | v47 | 9.05 | 50.8 | 0.00 | 0 | 0/12 |
| users8 | DuckDB | 25.22 | 157.3 | 0.00 | 0 | 0/12 |
| users8 | active-cache | 9.22 | 51.6 | 0.00 | 0 | 0/12 |
| users8 | active-span | 9.56 | 52.2 | 0.00 | 0 | 0/12 |
| distinct-one | v47 | 23.86 | 149.7 | 0.00 | 0 | 0/12 |
| distinct-one | DuckDB | 27.76 | 182.4 | 0.00 | 0 | 0/12 |
| distinct-one | active-cache | 23.51 | 146.2 | 0.00 | 0 | 0/12 |
| distinct-one | active-span | 24.70 | 151.7 | 0.00 | 0 | 0/12 |
| report-Q15-8 | v47 | 51.47 | 277.7 | 0.00 | 0 | 0/12 |
| report-Q15-8 | DuckDB | 63.34 | 414.0 | 0.00 | 0 | 0/12 |
| report-Q15-8 | active-cache | 55.68 | 281.1 | 0.00 | 0 | 0/12 |
| report-Q15-8 | active-span | 51.86 | 290.6 | 0.00 | 0 | 0/12 |

[active48-a](active48-a-stats.csv)
