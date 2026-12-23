### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q8 grouped count | DuckDB | 26.56 | 172.6 | 0.00 | 0 | 0/12 |
| Q8 grouped count | group-pass | 2.97 | 19.4 | 0.00 | 0 | 0/12 |
| Q8 grouped count | group-neighbor | 2.91 | 18.7 | 0.00 | 0 | 0/12 |
| Q8 grouped count | v45 | 2.87 | 18.7 | 0.00 | 0 | 0/12 |
| taxi-id-group | DuckDB | 23.70 | 170.6 | 0.00 | 0 | 0/12 |
| taxi-id-group | group-pass | 7.42 | 54.7 | 0.00 | 0 | 0/12 |
| taxi-id-group | group-neighbor | 7.40 | 53.7 | 0.00 | 0 | 0/12 |
| taxi-id-group | v45 | 7.27 | 53.2 | 0.00 | 0 | 0/12 |
| quantity-id-group | DuckDB | 54.94 | 411.8 | 0.00 | 0 | 0/12 |
| quantity-id-group | group-pass | 10.67 | 79.6 | 0.00 | 0 | 0/12 |
| quantity-id-group | group-neighbor | 10.80 | 79.6 | 0.00 | 0 | 0/12 |
| quantity-id-group | v45 | 10.39 | 78.8 | 0.00 | 0 | 0/12 |
| refresh-id-group | DuckDB | 93.45 | 689.8 | 0.00 | 0 | 0/12 |
| refresh-id-group | group-pass | 9.52 | 64.2 | 0.00 | 0 | 0/12 |
| refresh-id-group | group-neighbor | 8.47 | 62.5 | 0.00 | 0 | 0/12 |
| refresh-id-group | v45 | 8.76 | 63.7 | 0.00 | 0 | 0/12 |
| region-id-group | DuckDB | 8.12 | 48.9 | 0.00 | 0 | 0/12 |
| region-id-group | group-pass | 4.06 | 27.4 | 0.00 | 0 | 0/12 |
| region-id-group | group-neighbor | 3.98 | 26.7 | 0.00 | 0 | 0/12 |
| region-id-group | v45 | 3.97 | 27.1 | 0.00 | 0 | 0/12 |
| day-id-group | DuckDB | 53.62 | 385.8 | 0.00 | 0 | 0/12 |
| day-id-group | group-pass | 2.58 | 15.3 | 0.00 | 0 | 0/12 |
| day-id-group | group-neighbor | 2.67 | 15.1 | 0.00 | 0 | 0/12 |
| day-id-group | v45 | 2.28 | 14.1 | 0.00 | 0 | 0/12 |
| pairs-runs | DuckDB | 15.97 | 104.0 | 0.00 | 0 | 0/12 |
| pairs-runs | group-pass | 6.80 | 36.5 | 0.00 | 0 | 0/12 |
| pairs-runs | group-neighbor | 7.10 | 38.0 | 0.00 | 0 | 0/12 |
| pairs-runs | v45 | 7.63 | 44.2 | 0.00 | 0 | 0/12 |
| pairs-shuffled | DuckDB | 27.18 | 193.2 | 0.00 | 0 | 0/12 |
| pairs-shuffled | group-pass | 21.51 | 126.1 | 0.00 | 0 | 0/12 |
| pairs-shuffled | group-neighbor | 22.03 | 126.6 | 0.00 | 0 | 0/12 |
| pairs-shuffled | v45 | 20.39 | 119.2 | 0.00 | 0 | 0/12 |
| report-Q9-8 | DuckDB | 35.13 | 198.7 | 0.00 | 0 | 0/12 |
| report-Q9-8 | group-pass | 26.33 | 135.7 | 0.00 | 0 | 0/12 |
| report-Q9-8 | group-neighbor | 27.17 | 136.9 | 0.00 | 0 | 0/12 |
| report-Q9-8 | v45 | 26.92 | 137.9 | 0.00 | 0 | 0/12 |
| report-Q9-100 | DuckDB | 416.16 | 3215.2 | 0.00 | 0 | 0/12 |
| report-Q9-100 | group-pass | 225.95 | 1548.1 | 0.00 | 0 | 0/12 |
| report-Q9-100 | group-neighbor | 228.90 | 1556.4 | 0.00 | 0 | 0/12 |
| report-Q9-100 | v45 | 234.35 | 1604.8 | 0.00 | 0 | 0/12 |

[group46a](group46a-stats.csv)
