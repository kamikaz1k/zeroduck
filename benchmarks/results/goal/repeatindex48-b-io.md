### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q15-8 | v47 | 52.61 | 271.4 | 0.00 | 0 | 0/12 |
| report-Q15-8 | DuckDB | 63.57 | 416.6 | 0.00 | 0 | 0/12 |
| report-Q15-8 | reduce-offset | 53.26 | 297.1 | 0.00 | 0 | 0/12 |
| report-Q15-8 | reduce-index | 51.00 | 271.4 | 0.00 | 0 | 0/12 |
| distinct-one | v47 | 25.15 | 160.3 | 0.00 | 0 | 0/12 |
| distinct-one | DuckDB | 32.00 | 215.5 | 0.00 | 0 | 0/12 |
| distinct-one | reduce-offset | 23.87 | 157.3 | 0.00 | 0 | 0/12 |
| distinct-one | reduce-index | 24.12 | 155.3 | 0.00 | 0 | 0/12 |
| users8 | v47 | 9.81 | 52.9 | 0.00 | 0 | 0/12 |
| users8 | DuckDB | 24.17 | 152.5 | 0.00 | 0 | 0/12 |
| users8 | reduce-offset | 9.86 | 51.2 | 0.00 | 0 | 0/12 |
| users8 | reduce-index | 10.01 | 51.8 | 0.00 | 0 | 0/12 |
| distinct-hot | v47 | 11.80 | 68.8 | 0.00 | 0 | 0/12 |
| distinct-hot | DuckDB | 22.30 | 139.2 | 0.00 | 0 | 3/12 |
| distinct-hot | reduce-offset | 11.38 | 65.3 | 0.00 | 0 | 0/12 |
| distinct-hot | reduce-index | 12.23 | 68.7 | 0.00 | 0 | 0/12 |
| distinct-sparse | v47 | 6.36 | 34.7 | 0.00 | 0 | 0/12 |
| distinct-sparse | DuckDB | 6.50 | 33.5 | 0.00 | 0 | 1/12 |
| distinct-sparse | reduce-offset | 5.91 | 33.4 | 0.00 | 0 | 0/12 |
| distinct-sparse | reduce-index | 5.74 | 33.3 | 0.00 | 0 | 0/12 |
| distinct-wide | v47 | 10.64 | 64.5 | 0.00 | 0 | 0/12 |
| distinct-wide | DuckDB | 18.71 | 114.4 | 0.00 | 0 | 0/12 |
| distinct-wide | reduce-offset | 12.27 | 76.2 | 0.00 | 0 | 0/12 |
| distinct-wide | reduce-index | 10.11 | 62.3 | 0.00 | 0 | 0/12 |
| pairs-refresh | v47 | 27.10 | 148.5 | 0.00 | 0 | 0/12 |
| pairs-refresh | DuckDB | 39.37 | 244.1 | 0.00 | 0 | 0/12 |
| pairs-refresh | reduce-offset | 27.83 | 155.6 | 0.00 | 0 | 0/12 |
| pairs-refresh | reduce-index | 31.72 | 172.3 | 0.00 | 0 | 0/12 |
| pairs-counter | v47 | 16.85 | 90.2 | 0.00 | 0 | 0/12 |
| pairs-counter | DuckDB | 31.99 | 193.2 | 0.00 | 0 | 0/12 |
| pairs-counter | reduce-offset | 15.78 | 83.8 | 0.00 | 0 | 0/12 |
| pairs-counter | reduce-index | 15.56 | 84.3 | 0.00 | 0 | 0/12 |
| pairs-engine | v47 | 22.74 | 126.7 | 0.00 | 0 | 0/12 |
| pairs-engine | DuckDB | 40.53 | 244.6 | 0.00 | 0 | 0/12 |
| pairs-engine | reduce-offset | 21.55 | 121.8 | 0.00 | 0 | 0/12 |
| pairs-engine | reduce-index | 22.49 | 117.5 | 0.00 | 0 | 0/12 |
| pairs-regions | v47 | 20.90 | 98.8 | 0.00 | 0 | 0/12 |
| pairs-regions | DuckDB | 16.94 | 109.8 | 0.00 | 0 | 0/12 |
| pairs-regions | reduce-offset | 20.74 | 99.5 | 0.00 | 0 | 0/12 |
| pairs-regions | reduce-index | 20.00 | 95.9 | 0.00 | 0 | 0/12 |
| pairs-quantity | v47 | 596.34 | 4363.5 | 0.00 | 0 | 0/12 |
| pairs-quantity | DuckDB | 567.58 | 4451.4 | 0.00 | 0 | 0/12 |
| pairs-quantity | reduce-offset | 564.57 | 4147.4 | 0.00 | 0 | 0/12 |
| pairs-quantity | reduce-index | 595.94 | 4402.7 | 0.00 | 0 | 0/12 |
| pairs-taxi | v47 | 175.38 | 1090.2 | 0.00 | 0 | 0/12 |
| pairs-taxi | DuckDB | 106.47 | 805.1 | 0.00 | 0 | 0/12 |
| pairs-taxi | reduce-offset | 223.15 | 1476.3 | 0.00 | 0 | 0/12 |
| pairs-taxi | reduce-index | 177.61 | 1155.3 | 0.00 | 0 | 0/12 |
| pairs-shuffled | v47 | 22.61 | 132.2 | 0.00 | 0 | 0/12 |
| pairs-shuffled | DuckDB | 30.56 | 219.8 | 0.00 | 0 | 0/12 |
| pairs-shuffled | reduce-offset | 21.76 | 132.4 | 0.00 | 0 | 0/12 |
| pairs-shuffled | reduce-index | 20.82 | 128.0 | 0.00 | 0 | 0/12 |
| pairs-runs | v47 | 7.32 | 41.8 | 0.00 | 0 | 0/12 |
| pairs-runs | DuckDB | 16.34 | 105.8 | 0.00 | 0 | 0/12 |
| pairs-runs | reduce-offset | 7.12 | 40.4 | 0.00 | 0 | 0/12 |
| pairs-runs | reduce-index | 7.03 | 40.1 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v47 | 46.97 | 247.1 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 85.01 | 549.7 | 0.00 | 0 | 0/12 |
| report-Q14-8 | reduce-offset | 54.65 | 295.5 | 0.00 | 0 | 0/12 |
| report-Q14-8 | reduce-index | 53.36 | 280.4 | 0.00 | 0 | 0/12 |
| report-Q11-8 | v47 | 10.36 | 47.0 | 0.00 | 0 | 0/12 |
| report-Q11-8 | DuckDB | 13.75 | 69.8 | 0.00 | 0 | 0/12 |
| report-Q11-8 | reduce-offset | 10.02 | 46.1 | 0.00 | 0 | 0/12 |
| report-Q11-8 | reduce-index | 9.57 | 46.9 | 0.00 | 0 | 0/12 |
| report-Q9-8 | v47 | 26.22 | 131.0 | 0.00 | 0 | 0/12 |
| report-Q9-8 | DuckDB | 34.18 | 212.0 | 0.00 | 0 | 0/12 |
| report-Q9-8 | reduce-offset | 25.51 | 131.8 | 0.00 | 0 | 0/12 |
| report-Q9-8 | reduce-index | 25.91 | 130.1 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v47 | 458.54 | 3340.5 | 0.00 | 0 | 4/12 |
| report-Q14-100 | DuckDB | 947.42 | 7308.9 | 6.15 | 0 | 11/12 |
| report-Q14-100 | reduce-offset | 419.69 | 3067.7 | 0.00 | 0 | 3/12 |
| report-Q14-100 | reduce-index | 416.80 | 2983.7 | 0.00 | 0 | 3/12 |
| report-Q11-100 | v47 | 62.17 | 426.5 | 0.00 | 0 | 1/12 |
| report-Q11-100 | DuckDB | 178.08 | 1346.2 | 0.00 | 0 | 1/12 |
| report-Q11-100 | reduce-offset | 59.60 | 432.0 | 0.00 | 0 | 0/12 |
| report-Q11-100 | reduce-index | 55.14 | 390.4 | 0.00 | 0 | 0/12 |
| report-Q9-100 | v47 | 288.67 | 1924.1 | 0.00 | 0 | 0/12 |
| report-Q9-100 | DuckDB | 552.59 | 4250.9 | 0.00 | 0 | 0/12 |
| report-Q9-100 | reduce-offset | 241.92 | 1651.9 | 0.00 | 0 | 0/12 |
| report-Q9-100 | reduce-index | 276.04 | 1919.4 | 0.00 | 0 | 0/12 |

[repeatindex48-b](repeatindex48-b-stats.csv)
