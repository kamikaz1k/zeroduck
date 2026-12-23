### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q9-100 | DuckDB | 462.51 | 3530.6 | 0.00 | 0 | 0/10 |
| report-Q9-100 | parts-128 | 241.83 | 1593.7 | 0.00 | 0 | 0/10 |
| report-Q9-100 | parts-256 | 236.39 | 1643.9 | 0.00 | 0 | 0/10 |
| report-Q9-100 | parts-512 | 265.17 | 1836.5 | 0.00 | 0 | 0/10 |
| report-Q9-100 | tag-eight | 239.27 | 1605.4 | 0.00 | 0 | 0/10 |
| report-Q11-100 | DuckDB | 134.04 | 983.7 | 0.00 | 0 | 0/10 |
| report-Q11-100 | parts-128 | 62.72 | 434.9 | 0.00 | 0 | 0/10 |
| report-Q11-100 | parts-256 | 64.58 | 464.3 | 0.00 | 0 | 0/10 |
| report-Q11-100 | parts-512 | 60.40 | 435.7 | 0.00 | 0 | 0/10 |
| report-Q11-100 | tag-eight | 65.51 | 473.9 | 0.00 | 0 | 0/10 |
| report-Q14-100 | DuckDB | 973.18 | 7482.3 | 10.48 | 0 | 7/10 |
| report-Q14-100 | parts-128 | 474.65 | 3434.7 | 0.00 | 0 | 2/10 |
| report-Q14-100 | parts-256 | 660.45 | 4904.8 | 0.00 | 0 | 2/10 |
| report-Q14-100 | parts-512 | 549.46 | 4023.5 | 0.00 | 0 | 3/10 |
| report-Q14-100 | tag-eight | 500.81 | 3682.2 | 0.00 | 0 | 0/10 |
| report-Q9-8 | DuckDB | 35.29 | 208.6 | 0.00 | 0 | 0/10 |
| report-Q9-8 | parts-128 | 28.80 | 148.0 | 0.00 | 0 | 0/10 |
| report-Q9-8 | parts-256 | 30.95 | 164.9 | 0.00 | 0 | 0/10 |
| report-Q9-8 | parts-512 | 36.05 | 179.4 | 0.00 | 0 | 0/10 |
| report-Q9-8 | tag-eight | 28.84 | 147.6 | 0.00 | 0 | 0/10 |
| report-Q11-8 | DuckDB | 13.97 | 69.8 | 0.00 | 0 | 0/10 |
| report-Q11-8 | parts-128 | 9.71 | 47.1 | 0.00 | 0 | 0/10 |
| report-Q11-8 | parts-256 | 10.06 | 50.0 | 0.00 | 0 | 0/10 |
| report-Q11-8 | parts-512 | 12.13 | 58.5 | 0.00 | 0 | 0/10 |
| report-Q11-8 | tag-eight | 9.42 | 47.3 | 0.00 | 0 | 0/10 |
| report-Q14-8 | DuckDB | 83.12 | 550.9 | 0.00 | 0 | 0/10 |
| report-Q14-8 | parts-128 | 50.37 | 261.0 | 0.00 | 0 | 0/10 |
| report-Q14-8 | parts-256 | 49.18 | 256.9 | 0.00 | 0 | 0/10 |
| report-Q14-8 | parts-512 | 50.25 | 265.4 | 0.00 | 0 | 0/10 |
| report-Q14-8 | tag-eight | 51.81 | 262.8 | 0.00 | 0 | 0/10 |
| pairs-runs | DuckDB | 16.33 | 106.2 | 0.00 | 0 | 0/10 |
| pairs-runs | parts-128 | 8.24 | 45.5 | 0.00 | 0 | 0/10 |
| pairs-runs | parts-256 | 9.33 | 53.7 | 0.00 | 0 | 0/10 |
| pairs-runs | parts-512 | 10.42 | 60.9 | 0.00 | 0 | 0/10 |
| pairs-runs | tag-eight | 7.76 | 42.6 | 0.00 | 0 | 0/10 |
| pairs-shuffled | DuckDB | 30.86 | 209.5 | 0.00 | 0 | 0/10 |
| pairs-shuffled | parts-128 | 24.90 | 155.2 | 0.00 | 0 | 0/10 |
| pairs-shuffled | parts-256 | 32.68 | 212.8 | 0.00 | 0 | 0/10 |
| pairs-shuffled | parts-512 | 35.98 | 245.4 | 0.00 | 0 | 0/10 |
| pairs-shuffled | tag-eight | 21.02 | 121.3 | 0.00 | 0 | 0/10 |
| pairs-taxi | DuckDB | 102.34 | 778.9 | 0.00 | 0 | 0/10 |
| pairs-taxi | parts-128 | 171.89 | 1110.4 | 0.00 | 0 | 0/10 |
| pairs-taxi | parts-256 | 162.44 | 1080.0 | 0.00 | 0 | 0/10 |
| pairs-taxi | parts-512 | 172.30 | 1147.0 | 0.00 | 0 | 0/10 |
| pairs-taxi | tag-eight | 206.48 | 1345.5 | 0.00 | 0 | 0/10 |
| pairs-quantity | DuckDB | 631.73 | 4920.2 | 0.00 | 0 | 0/10 |
| pairs-quantity | parts-128 | 597.56 | 4395.6 | 0.00 | 0 | 0/10 |
| pairs-quantity | parts-256 | 675.74 | 5028.0 | 0.00 | 0 | 0/10 |
| pairs-quantity | parts-512 | 770.63 | 5825.2 | 0.00 | 0 | 0/10 |
| pairs-quantity | tag-eight | 599.70 | 4331.6 | 0.00 | 0 | 0/10 |
| pairs-regions | DuckDB | 26.53 | 179.9 | 0.00 | 0 | 0/10 |
| pairs-regions | parts-128 | 36.75 | 177.8 | 0.00 | 0 | 0/10 |
| pairs-regions | parts-256 | 31.33 | 160.9 | 0.00 | 0 | 0/10 |
| pairs-regions | parts-512 | 31.54 | 168.9 | 0.00 | 0 | 0/10 |
| pairs-regions | tag-eight | 26.21 | 128.5 | 0.00 | 0 | 0/10 |
| pairs-engine | DuckDB | 37.46 | 237.5 | 0.00 | 0 | 1/10 |
| pairs-engine | parts-128 | 21.64 | 122.0 | 0.00 | 0 | 0/10 |
| pairs-engine | parts-256 | 22.53 | 130.5 | 0.00 | 0 | 0/10 |
| pairs-engine | parts-512 | 25.37 | 145.1 | 0.00 | 0 | 0/10 |
| pairs-engine | tag-eight | 21.17 | 118.1 | 0.00 | 0 | 0/10 |
| pairs-counter | DuckDB | 48.97 | 307.3 | 0.00 | 0 | 0/10 |
| pairs-counter | parts-128 | 26.54 | 156.9 | 0.00 | 0 | 0/10 |
| pairs-counter | parts-256 | 28.08 | 161.3 | 0.00 | 0 | 0/10 |
| pairs-counter | parts-512 | 27.49 | 156.5 | 0.00 | 0 | 0/10 |
| pairs-counter | tag-eight | 24.81 | 132.3 | 0.00 | 0 | 0/10 |
| pairs-refresh | DuckDB | 33.63 | 210.9 | 0.00 | 0 | 0/10 |
| pairs-refresh | parts-128 | 25.14 | 140.1 | 0.00 | 0 | 0/10 |
| pairs-refresh | parts-256 | 25.01 | 145.6 | 0.00 | 0 | 0/10 |
| pairs-refresh | parts-512 | 29.16 | 159.1 | 0.00 | 0 | 0/10 |
| pairs-refresh | tag-eight | 24.50 | 138.0 | 0.00 | 0 | 0/10 |
| distinct-wide | DuckDB | 18.63 | 113.9 | 0.00 | 0 | 3/10 |
| distinct-wide | parts-128 | 11.22 | 65.7 | 0.00 | 0 | 0/10 |
| distinct-wide | parts-256 | 14.98 | 92.2 | 0.00 | 0 | 0/10 |
| distinct-wide | parts-512 | 17.30 | 112.8 | 0.00 | 0 | 0/10 |
| distinct-wide | tag-eight | 12.21 | 75.7 | 0.00 | 0 | 0/10 |
| distinct-sparse | DuckDB | 6.55 | 32.6 | 0.00 | 0 | 0/10 |
| distinct-sparse | parts-128 | 6.19 | 34.8 | 0.00 | 0 | 0/10 |
| distinct-sparse | parts-256 | 6.95 | 38.5 | 0.00 | 0 | 0/10 |
| distinct-sparse | parts-512 | 8.45 | 47.1 | 0.00 | 0 | 0/10 |
| distinct-sparse | tag-eight | 5.82 | 33.4 | 0.00 | 0 | 0/10 |
| distinct-hot | DuckDB | 18.70 | 118.9 | 0.00 | 0 | 3/10 |
| distinct-hot | parts-128 | 9.76 | 59.7 | 0.00 | 0 | 0/10 |
| distinct-hot | parts-256 | 11.44 | 70.6 | 0.00 | 0 | 0/10 |
| distinct-hot | parts-512 | 13.27 | 82.7 | 0.00 | 0 | 0/10 |
| distinct-hot | tag-eight | 9.58 | 56.9 | 0.00 | 0 | 0/10 |
| users8 | DuckDB | 23.55 | 139.9 | 0.00 | 0 | 0/10 |
| users8 | parts-128 | 10.21 | 52.1 | 0.00 | 0 | 0/10 |
| users8 | parts-256 | 9.60 | 51.1 | 0.00 | 0 | 0/10 |
| users8 | parts-512 | 9.34 | 51.0 | 0.00 | 0 | 0/10 |
| users8 | tag-eight | 9.25 | 50.2 | 0.00 | 0 | 0/10 |

[parts47-a](parts47-a-stats.csv)
