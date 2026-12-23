### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| distinct-hot | v47 | 10.17 | 57.8 | 0.00 | 0 | 0/12 |
| distinct-hot | DuckDB | 21.31 | 133.4 | 0.00 | 0 | 0/12 |
| distinct-hot | pair-span | 10.14 | 58.1 | 0.00 | 0 | 0/12 |
| distinct-hot | pair-raw | 10.33 | 58.0 | 0.00 | 0 | 0/12 |
| distinct-wide | v47 | 11.47 | 63.7 | 0.00 | 0 | 0/12 |
| distinct-wide | DuckDB | 19.57 | 112.3 | 0.00 | 0 | 0/12 |
| distinct-wide | pair-span | 9.70 | 55.3 | 0.00 | 0 | 0/12 |
| distinct-wide | pair-raw | 12.53 | 68.1 | 0.00 | 0 | 0/12 |
| pairs-quantity | v47 | 581.09 | 4292.2 | 0.00 | 0 | 0/12 |
| pairs-quantity | DuckDB | 548.58 | 4304.6 | 0.00 | 0 | 0/12 |
| pairs-quantity | pair-span | 532.61 | 3929.5 | 0.00 | 0 | 0/12 |
| pairs-quantity | pair-raw | 595.12 | 4375.7 | 0.00 | 0 | 0/12 |
| pairs-taxi | v47 | 170.81 | 1063.6 | 0.00 | 0 | 0/12 |
| pairs-taxi | DuckDB | 93.69 | 710.5 | 0.00 | 0 | 0/12 |
| pairs-taxi | pair-span | 164.19 | 1057.0 | 0.00 | 0 | 0/12 |
| pairs-taxi | pair-raw | 158.82 | 1006.8 | 0.00 | 0 | 0/12 |
| pairs-refresh | v47 | 25.50 | 140.9 | 0.00 | 0 | 0/12 |
| pairs-refresh | DuckDB | 34.95 | 217.8 | 0.00 | 0 | 0/12 |
| pairs-refresh | pair-span | 24.66 | 139.6 | 0.00 | 0 | 0/12 |
| pairs-refresh | pair-raw | 24.76 | 142.3 | 0.00 | 0 | 0/12 |
| pairs-counter | v47 | 15.88 | 84.5 | 0.00 | 0 | 0/12 |
| pairs-counter | DuckDB | 31.43 | 192.4 | 0.00 | 0 | 0/12 |
| pairs-counter | pair-span | 15.84 | 86.4 | 0.00 | 0 | 0/12 |
| pairs-counter | pair-raw | 15.70 | 81.6 | 0.00 | 0 | 0/12 |
| pairs-shuffled | v47 | 20.69 | 119.6 | 0.00 | 0 | 0/12 |
| pairs-shuffled | DuckDB | 29.23 | 202.5 | 0.00 | 0 | 0/12 |
| pairs-shuffled | pair-span | 20.74 | 119.7 | 0.00 | 0 | 0/12 |
| pairs-shuffled | pair-raw | 21.20 | 122.4 | 0.00 | 0 | 0/12 |
| pairs-runs | v47 | 7.53 | 43.3 | 0.00 | 0 | 0/12 |
| pairs-runs | DuckDB | 16.84 | 109.5 | 0.00 | 0 | 0/12 |
| pairs-runs | pair-span | 7.91 | 42.1 | 0.00 | 0 | 0/12 |
| pairs-runs | pair-raw | 7.87 | 45.9 | 0.00 | 0 | 0/12 |
| report-Q11-8 | v47 | 9.33 | 46.3 | 0.00 | 0 | 0/12 |
| report-Q11-8 | DuckDB | 14.02 | 67.4 | 0.00 | 0 | 0/12 |
| report-Q11-8 | pair-span | 8.92 | 44.3 | 0.00 | 0 | 0/12 |
| report-Q11-8 | pair-raw | 9.09 | 44.2 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v47 | 44.79 | 239.8 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 77.83 | 529.8 | 0.00 | 0 | 0/12 |
| report-Q14-8 | pair-span | 44.17 | 233.1 | 0.00 | 0 | 0/12 |
| report-Q14-8 | pair-raw | 45.41 | 244.8 | 0.00 | 0 | 0/12 |
| report-Q9-8 | v47 | 26.97 | 136.4 | 0.00 | 0 | 0/12 |
| report-Q9-8 | DuckDB | 34.18 | 217.0 | 0.00 | 0 | 0/12 |
| report-Q9-8 | pair-span | 27.00 | 131.3 | 0.00 | 0 | 0/12 |
| report-Q9-8 | pair-raw | 27.15 | 138.7 | 0.00 | 0 | 0/12 |
| report-Q11-100 | v47 | 54.11 | 381.8 | 0.00 | 0 | 0/12 |
| report-Q11-100 | DuckDB | 146.44 | 1055.9 | 0.00 | 0 | 0/12 |
| report-Q11-100 | pair-span | 52.31 | 367.0 | 0.00 | 0 | 0/12 |
| report-Q11-100 | pair-raw | 54.12 | 373.6 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v47 | 416.75 | 3018.2 | 0.00 | 0 | 0/12 |
| report-Q14-100 | DuckDB | 1118.48 | 8535.5 | 6.98 | 0 | 7/12 |
| report-Q14-100 | pair-span | 408.31 | 2949.3 | 0.00 | 0 | 0/12 |
| report-Q14-100 | pair-raw | 402.83 | 2892.4 | 0.00 | 0 | 0/12 |
| report-Q9-100 | v47 | 234.34 | 1571.6 | 0.00 | 0 | 0/12 |
| report-Q9-100 | DuckDB | 466.75 | 3580.0 | 0.00 | 0 | 0/12 |
| report-Q9-100 | pair-span | 248.87 | 1670.0 | 0.00 | 0 | 0/12 |
| report-Q9-100 | pair-raw | 241.94 | 1643.2 | 0.00 | 0 | 0/12 |

[span48-b](span48-b-stats.csv)
