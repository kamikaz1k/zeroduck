### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q8 grouped count | DuckDB | 26.61 | 172.6 | 0.00 | 0 | 0/8 |
| Q8 grouped count | group-pass | 3.10 | 19.8 | 0.00 | 0 | 0/8 |
| Q8 grouped count | group-neighbor | 2.88 | 19.0 | 0.00 | 0 | 0/8 |
| Q8 grouped count | v45 | 2.90 | 18.8 | 0.00 | 0 | 0/8 |
| report-Q9-100 | DuckDB | 410.00 | 3182.6 | 0.00 | 0 | 0/8 |
| report-Q9-100 | group-pass | 236.63 | 1607.5 | 0.00 | 0 | 0/8 |
| report-Q9-100 | group-neighbor | 246.15 | 1703.2 | 0.00 | 0 | 0/8 |
| report-Q9-100 | v45 | 241.51 | 1643.4 | 0.00 | 0 | 0/8 |
| report-Q9-8 | DuckDB | 30.92 | 198.7 | 0.00 | 0 | 0/8 |
| report-Q9-8 | group-pass | 26.73 | 134.1 | 0.00 | 0 | 0/8 |
| report-Q9-8 | group-neighbor | 26.55 | 134.3 | 0.00 | 0 | 0/8 |
| report-Q9-8 | v45 | 27.08 | 139.8 | 0.00 | 0 | 0/8 |
| pairs-shuffled | DuckDB | 29.16 | 195.6 | 0.00 | 0 | 0/8 |
| pairs-shuffled | group-pass | 21.56 | 125.6 | 0.00 | 0 | 0/8 |
| pairs-shuffled | group-neighbor | 21.61 | 125.2 | 0.00 | 0 | 0/8 |
| pairs-shuffled | v45 | 20.59 | 118.8 | 0.00 | 0 | 0/8 |
| pairs-runs | DuckDB | 15.07 | 101.7 | 0.00 | 0 | 0/8 |
| pairs-runs | group-pass | 6.41 | 34.3 | 0.00 | 0 | 0/8 |
| pairs-runs | group-neighbor | 6.67 | 34.3 | 0.00 | 0 | 0/8 |
| pairs-runs | v45 | 7.00 | 39.8 | 0.00 | 0 | 0/8 |
| day-id-group | DuckDB | 52.67 | 372.2 | 0.00 | 0 | 0/8 |
| day-id-group | group-pass | 2.19 | 13.4 | 0.00 | 0 | 0/8 |
| day-id-group | group-neighbor | 2.16 | 13.0 | 0.00 | 0 | 0/8 |
| day-id-group | v45 | 2.13 | 13.4 | 0.00 | 0 | 0/8 |
| region-id-group | DuckDB | 8.18 | 48.9 | 0.00 | 0 | 0/8 |
| region-id-group | group-pass | 4.01 | 27.4 | 0.00 | 0 | 0/8 |
| region-id-group | group-neighbor | 3.99 | 26.2 | 0.00 | 0 | 0/8 |
| region-id-group | v45 | 3.94 | 27.2 | 0.00 | 0 | 0/8 |
| refresh-id-group | DuckDB | 89.98 | 657.6 | 0.00 | 0 | 0/8 |
| refresh-id-group | group-pass | 9.08 | 63.6 | 0.00 | 0 | 0/8 |
| refresh-id-group | group-neighbor | 8.89 | 65.6 | 0.00 | 0 | 0/8 |
| refresh-id-group | v45 | 8.39 | 61.8 | 0.00 | 0 | 0/8 |
| quantity-id-group | DuckDB | 53.64 | 413.4 | 0.00 | 0 | 0/8 |
| quantity-id-group | group-pass | 10.45 | 79.0 | 0.00 | 0 | 0/8 |
| quantity-id-group | group-neighbor | 10.38 | 78.7 | 0.00 | 0 | 0/8 |
| quantity-id-group | v45 | 10.40 | 78.7 | 0.00 | 0 | 0/8 |
| taxi-id-group | DuckDB | 35.83 | 259.3 | 0.00 | 0 | 0/8 |
| taxi-id-group | group-pass | 8.97 | 65.9 | 0.00 | 0 | 0/8 |
| taxi-id-group | group-neighbor | 9.71 | 71.3 | 0.00 | 0 | 0/8 |
| taxi-id-group | v45 | 10.51 | 77.2 | 0.00 | 0 | 0/8 |

[group46b](group46b-stats.csv)
