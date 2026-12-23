### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q9-100 | DuckDB | 444.02 | 3369.8 | 0.00 | 0 | 0/8 |
| report-Q9-100 | span-block | 230.68 | 1550.9 | 0.00 | 0 | 0/8 |
| report-Q9-100 | span-recent | 235.06 | 1594.6 | 0.00 | 0 | 0/8 |
| report-Q9-100 | span-int | 228.43 | 1531.1 | 0.00 | 0 | 0/8 |
| report-Q9-8 | DuckDB | 35.31 | 229.2 | 0.00 | 0 | 0/8 |
| report-Q9-8 | span-block | 29.95 | 144.9 | 0.00 | 0 | 0/8 |
| report-Q9-8 | span-recent | 26.79 | 133.8 | 0.00 | 0 | 0/8 |
| report-Q9-8 | span-int | 26.47 | 133.9 | 0.00 | 0 | 0/8 |
| report-Q14-8 | DuckDB | 104.53 | 706.1 | 0.00 | 0 | 0/8 |
| report-Q14-8 | span-block | 54.91 | 284.3 | 0.00 | 0 | 0/8 |
| report-Q14-8 | span-recent | 53.39 | 293.4 | 0.00 | 0 | 0/8 |
| report-Q14-8 | span-int | 54.73 | 288.7 | 0.00 | 0 | 0/8 |
| report-Q11-8 | DuckDB | 13.06 | 67.4 | 0.00 | 0 | 0/8 |
| report-Q11-8 | span-block | 9.62 | 48.6 | 0.00 | 0 | 0/8 |
| report-Q11-8 | span-recent | 10.16 | 47.3 | 0.00 | 0 | 0/8 |
| report-Q11-8 | span-int | 10.58 | 49.8 | 0.00 | 0 | 0/8 |
| pairs-refresh | DuckDB | 36.44 | 213.6 | 0.00 | 0 | 0/8 |
| pairs-refresh | span-block | 20.95 | 124.1 | 0.00 | 0 | 0/8 |
| pairs-refresh | span-recent | 20.87 | 123.3 | 0.00 | 0 | 0/8 |
| pairs-refresh | span-int | 25.45 | 143.2 | 0.00 | 0 | 0/8 |
| pairs-taxi | DuckDB | 97.19 | 741.4 | 0.00 | 0 | 0/8 |
| pairs-taxi | span-block | 83.25 | 537.4 | 0.00 | 0 | 0/8 |
| pairs-taxi | span-recent | 80.75 | 529.1 | 0.00 | 0 | 0/8 |
| pairs-taxi | span-int | 164.84 | 1038.4 | 0.00 | 0 | 0/8 |
| pairs-engine | DuckDB | 37.27 | 225.5 | 0.00 | 0 | 0/8 |
| pairs-engine | span-block | 19.45 | 109.8 | 0.00 | 0 | 0/8 |
| pairs-engine | span-recent | 18.44 | 107.0 | 0.00 | 0 | 0/8 |
| pairs-engine | span-int | 19.92 | 113.3 | 0.00 | 0 | 0/8 |
| pairs-runs | DuckDB | 15.57 | 103.4 | 0.00 | 0 | 0/8 |
| pairs-runs | span-block | 7.28 | 40.7 | 0.00 | 0 | 0/8 |
| pairs-runs | span-recent | 7.29 | 41.1 | 0.00 | 0 | 0/8 |
| pairs-runs | span-int | 7.27 | 40.8 | 0.00 | 0 | 0/8 |
| pairs-shuffled | DuckDB | 29.51 | 212.4 | 0.00 | 0 | 0/8 |
| pairs-shuffled | span-block | 23.34 | 142.3 | 0.00 | 0 | 0/8 |
| pairs-shuffled | span-recent | 22.26 | 126.3 | 0.00 | 0 | 0/8 |
| pairs-shuffled | span-int | 26.35 | 159.9 | 0.00 | 0 | 0/8 |
| pairs-regions | DuckDB | 21.91 | 150.7 | 0.00 | 0 | 0/8 |
| pairs-regions | span-block | 21.91 | 108.5 | 0.00 | 0 | 0/8 |
| pairs-regions | span-recent | 24.23 | 120.4 | 0.00 | 0 | 0/8 |
| pairs-regions | span-int | 25.32 | 122.7 | 0.00 | 0 | 0/8 |
| pairs-counter | DuckDB | 35.29 | 208.1 | 0.00 | 0 | 0/8 |
| pairs-counter | span-block | 16.68 | 87.7 | 0.00 | 0 | 0/8 |
| pairs-counter | span-recent | 16.56 | 87.5 | 0.00 | 0 | 0/8 |
| pairs-counter | span-int | 15.99 | 86.8 | 0.00 | 0 | 0/8 |
| pairs-quantity | DuckDB | 536.10 | 4117.2 | 0.00 | 0 | 1/8 |
| pairs-quantity | span-block | 619.22 | 4541.0 | 0.00 | 0 | 0/8 |
| pairs-quantity | span-recent | 615.03 | 4565.1 | 0.00 | 0 | 1/8 |
| pairs-quantity | span-int | 591.16 | 4312.7 | 0.00 | 0 | 0/8 |
| distinct-hot | DuckDB | 19.93 | 115.3 | 0.00 | 0 | 1/8 |
| distinct-hot | span-block | 10.90 | 58.5 | 0.00 | 0 | 0/8 |
| distinct-hot | span-recent | 9.78 | 55.6 | 0.00 | 0 | 0/8 |
| distinct-hot | span-int | 9.34 | 53.7 | 0.00 | 0 | 0/8 |
| distinct-sparse | DuckDB | 6.11 | 31.8 | 0.00 | 0 | 2/8 |
| distinct-sparse | span-block | 5.91 | 32.8 | 0.00 | 0 | 0/8 |
| distinct-sparse | span-recent | 5.89 | 32.1 | 0.00 | 0 | 0/8 |
| distinct-sparse | span-int | 5.59 | 32.4 | 0.00 | 0 | 0/8 |
| distinct-wide | DuckDB | 19.92 | 119.9 | 0.00 | 0 | 2/8 |
| distinct-wide | span-block | 11.98 | 71.7 | 0.00 | 0 | 0/8 |
| distinct-wide | span-recent | 11.01 | 64.7 | 0.00 | 0 | 0/8 |
| distinct-wide | span-int | 9.50 | 52.4 | 0.00 | 0 | 0/8 |
| distinct-one | DuckDB | 27.95 | 186.7 | 0.00 | 0 | 1/8 |
| distinct-one | span-block | 23.69 | 147.7 | 0.00 | 0 | 0/8 |
| distinct-one | span-recent | 24.91 | 156.4 | 0.00 | 0 | 0/8 |
| distinct-one | span-int | 24.59 | 153.7 | 0.00 | 0 | 0/8 |

[block46-a](block46-a-stats.csv)
