### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| distinct-one | DuckDB | 33.52 | 234.1 | 0.00 | 0 | 0/8 |
| distinct-one | span-recent | 27.73 | 165.0 | 0.00 | 0 | 0/8 |
| distinct-one | span-block | 25.92 | 165.5 | 0.00 | 0 | 0/8 |
| distinct-one | span-int | 26.66 | 166.0 | 0.00 | 0 | 0/8 |
| distinct-wide | DuckDB | 21.00 | 131.6 | 0.00 | 0 | 3/8 |
| distinct-wide | span-recent | 12.63 | 75.3 | 0.00 | 0 | 0/8 |
| distinct-wide | span-block | 11.63 | 75.2 | 0.00 | 0 | 0/8 |
| distinct-wide | span-int | 13.90 | 61.1 | 0.00 | 0 | 0/8 |
| distinct-sparse | DuckDB | 6.72 | 33.4 | 0.00 | 0 | 1/8 |
| distinct-sparse | span-recent | 5.99 | 34.6 | 0.00 | 0 | 0/8 |
| distinct-sparse | span-block | 5.96 | 34.1 | 0.00 | 0 | 0/8 |
| distinct-sparse | span-int | 5.87 | 33.3 | 0.00 | 0 | 0/8 |
| distinct-hot | DuckDB | 19.19 | 119.6 | 0.00 | 0 | 3/8 |
| distinct-hot | span-recent | 9.88 | 58.9 | 0.00 | 0 | 0/8 |
| distinct-hot | span-block | 9.79 | 58.0 | 0.00 | 0 | 0/8 |
| distinct-hot | span-int | 10.14 | 56.1 | 0.00 | 0 | 0/8 |
| pairs-quantity | DuckDB | 553.47 | 4349.4 | 0.00 | 0 | 0/8 |
| pairs-quantity | span-recent | 600.55 | 4439.9 | 0.00 | 0 | 0/8 |
| pairs-quantity | span-block | 677.33 | 4997.0 | 0.00 | 0 | 0/8 |
| pairs-quantity | span-int | 684.21 | 5081.7 | 0.00 | 0 | 0/8 |
| pairs-counter | DuckDB | 34.41 | 203.3 | 0.00 | 0 | 0/8 |
| pairs-counter | span-recent | 18.27 | 94.4 | 0.00 | 0 | 0/8 |
| pairs-counter | span-block | 17.31 | 94.7 | 0.00 | 0 | 0/8 |
| pairs-counter | span-int | 16.62 | 91.3 | 0.00 | 0 | 0/8 |
| pairs-regions | DuckDB | 35.59 | 209.0 | 0.00 | 0 | 0/8 |
| pairs-regions | span-recent | 34.79 | 141.2 | 0.00 | 0 | 0/8 |
| pairs-regions | span-block | 30.88 | 144.6 | 0.00 | 0 | 0/8 |
| pairs-regions | span-int | 36.50 | 172.9 | 0.00 | 0 | 0/8 |
| pairs-shuffled | DuckDB | 30.22 | 210.9 | 0.00 | 0 | 0/8 |
| pairs-shuffled | span-recent | 21.33 | 127.9 | 0.00 | 0 | 0/8 |
| pairs-shuffled | span-block | 21.49 | 129.2 | 0.00 | 0 | 0/8 |
| pairs-shuffled | span-int | 23.00 | 136.3 | 0.00 | 0 | 0/8 |
| pairs-runs | DuckDB | 17.54 | 115.7 | 0.00 | 0 | 0/8 |
| pairs-runs | span-recent | 7.87 | 44.7 | 0.00 | 0 | 0/8 |
| pairs-runs | span-block | 8.12 | 45.9 | 0.00 | 0 | 0/8 |
| pairs-runs | span-int | 8.12 | 45.6 | 0.00 | 0 | 0/8 |
| pairs-engine | DuckDB | 36.97 | 218.5 | 0.00 | 0 | 0/8 |
| pairs-engine | span-recent | 20.68 | 113.0 | 0.00 | 0 | 0/8 |
| pairs-engine | span-block | 19.36 | 110.7 | 0.00 | 0 | 0/8 |
| pairs-engine | span-int | 21.16 | 116.1 | 0.00 | 0 | 0/8 |
| pairs-taxi | DuckDB | 97.42 | 738.3 | 0.00 | 0 | 0/8 |
| pairs-taxi | span-recent | 82.75 | 540.1 | 0.00 | 0 | 0/8 |
| pairs-taxi | span-block | 84.97 | 546.7 | 0.00 | 0 | 0/8 |
| pairs-taxi | span-int | 173.26 | 1108.5 | 0.00 | 0 | 0/8 |
| pairs-refresh | DuckDB | 35.56 | 220.2 | 0.00 | 0 | 0/8 |
| pairs-refresh | span-recent | 19.39 | 117.8 | 0.00 | 0 | 0/8 |
| pairs-refresh | span-block | 21.86 | 123.3 | 0.00 | 0 | 0/8 |
| pairs-refresh | span-int | 26.63 | 144.7 | 0.00 | 0 | 0/8 |
| report-Q11-8 | DuckDB | 13.35 | 69.9 | 0.00 | 0 | 0/8 |
| report-Q11-8 | span-recent | 10.35 | 50.7 | 0.00 | 0 | 0/8 |
| report-Q11-8 | span-block | 9.53 | 48.1 | 0.00 | 0 | 0/8 |
| report-Q11-8 | span-int | 10.69 | 48.3 | 0.00 | 0 | 0/8 |
| report-Q14-8 | DuckDB | 72.85 | 496.1 | 0.00 | 0 | 1/8 |
| report-Q14-8 | span-recent | 48.29 | 250.8 | 0.00 | 0 | 0/8 |
| report-Q14-8 | span-block | 48.20 | 248.2 | 0.00 | 0 | 0/8 |
| report-Q14-8 | span-int | 49.23 | 248.5 | 0.00 | 0 | 0/8 |
| report-Q9-8 | DuckDB | 33.61 | 198.3 | 0.00 | 0 | 0/8 |
| report-Q9-8 | span-recent | 26.00 | 129.8 | 0.00 | 0 | 0/8 |
| report-Q9-8 | span-block | 26.08 | 128.3 | 0.00 | 0 | 0/8 |
| report-Q9-8 | span-int | 26.34 | 125.8 | 0.00 | 0 | 0/8 |
| report-Q9-100 | DuckDB | 420.15 | 3226.4 | 0.00 | 0 | 0/8 |
| report-Q9-100 | span-recent | 213.74 | 1454.4 | 0.00 | 0 | 0/8 |
| report-Q9-100 | span-block | 216.01 | 1454.6 | 0.00 | 0 | 0/8 |
| report-Q9-100 | span-int | 205.69 | 1385.0 | 0.00 | 0 | 0/8 |

[block46-b](block46-b-stats.csv)
