### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| users8 | DuckDB | 25.06 | 147.7 | 0.00 | 0 | 0/10 |
| users8 | parts-512 | 9.73 | 53.1 | 0.00 | 0 | 0/10 |
| users8 | parts-256 | 9.81 | 53.7 | 0.00 | 0 | 0/10 |
| users8 | parts-128 | 9.29 | 51.8 | 0.00 | 0 | 0/10 |
| users8 | tag-eight | 9.66 | 51.8 | 0.00 | 0 | 0/10 |
| distinct-hot | DuckDB | 18.39 | 116.0 | 0.00 | 0 | 1/10 |
| distinct-hot | parts-512 | 13.41 | 83.4 | 0.00 | 0 | 0/10 |
| distinct-hot | parts-256 | 10.58 | 61.4 | 0.00 | 0 | 0/10 |
| distinct-hot | parts-128 | 10.06 | 59.6 | 0.00 | 0 | 0/10 |
| distinct-hot | tag-eight | 9.56 | 54.3 | 0.00 | 0 | 0/10 |
| distinct-sparse | DuckDB | 7.05 | 33.8 | 0.00 | 0 | 2/10 |
| distinct-sparse | parts-512 | 8.50 | 46.4 | 0.00 | 0 | 0/10 |
| distinct-sparse | parts-256 | 7.06 | 40.2 | 0.00 | 0 | 0/10 |
| distinct-sparse | parts-128 | 6.28 | 35.5 | 0.00 | 0 | 0/10 |
| distinct-sparse | tag-eight | 5.89 | 33.0 | 0.00 | 0 | 0/10 |
| distinct-wide | DuckDB | 20.18 | 126.6 | 0.00 | 0 | 3/10 |
| distinct-wide | parts-512 | 14.95 | 97.0 | 0.00 | 0 | 0/10 |
| distinct-wide | parts-256 | 15.36 | 98.9 | 0.00 | 0 | 0/10 |
| distinct-wide | parts-128 | 11.83 | 74.7 | 0.00 | 0 | 0/10 |
| distinct-wide | tag-eight | 10.18 | 63.3 | 0.00 | 0 | 0/10 |
| pairs-refresh | DuckDB | 41.74 | 255.4 | 0.00 | 0 | 0/10 |
| pairs-refresh | parts-512 | 32.37 | 189.3 | 0.00 | 0 | 0/10 |
| pairs-refresh | parts-256 | 26.08 | 151.4 | 0.00 | 0 | 0/10 |
| pairs-refresh | parts-128 | 27.46 | 154.6 | 0.00 | 0 | 0/10 |
| pairs-refresh | tag-eight | 34.36 | 204.2 | 0.00 | 0 | 0/10 |
| pairs-counter | DuckDB | 33.26 | 201.9 | 0.00 | 0 | 1/10 |
| pairs-counter | parts-512 | 18.45 | 102.6 | 0.00 | 0 | 0/10 |
| pairs-counter | parts-256 | 18.46 | 102.5 | 0.00 | 0 | 0/10 |
| pairs-counter | parts-128 | 17.10 | 94.8 | 0.00 | 0 | 0/10 |
| pairs-counter | tag-eight | 17.92 | 96.0 | 0.00 | 0 | 0/10 |
| pairs-engine | DuckDB | 47.03 | 300.9 | 0.00 | 0 | 0/10 |
| pairs-engine | parts-512 | 27.80 | 157.7 | 0.00 | 0 | 0/10 |
| pairs-engine | parts-256 | 30.45 | 180.0 | 0.00 | 0 | 0/10 |
| pairs-engine | parts-128 | 29.03 | 160.2 | 0.00 | 0 | 0/10 |
| pairs-engine | tag-eight | 23.91 | 133.5 | 0.00 | 0 | 0/10 |
| pairs-regions | DuckDB | 24.65 | 150.7 | 0.00 | 0 | 0/10 |
| pairs-regions | parts-512 | 25.13 | 126.4 | 0.00 | 0 | 0/10 |
| pairs-regions | parts-256 | 27.73 | 148.5 | 0.00 | 0 | 0/10 |
| pairs-regions | parts-128 | 24.75 | 124.2 | 0.00 | 0 | 0/10 |
| pairs-regions | tag-eight | 23.53 | 118.8 | 0.00 | 0 | 0/10 |
| pairs-quantity | DuckDB | 605.88 | 4714.3 | 0.00 | 0 | 0/10 |
| pairs-quantity | parts-512 | 704.60 | 5275.5 | 0.00 | 0 | 0/10 |
| pairs-quantity | parts-256 | 595.19 | 4431.4 | 0.00 | 0 | 0/10 |
| pairs-quantity | parts-128 | 577.91 | 4320.0 | 0.00 | 0 | 0/10 |
| pairs-quantity | tag-eight | 617.22 | 4547.5 | 0.00 | 0 | 0/10 |
| pairs-taxi | DuckDB | 98.87 | 754.3 | 0.00 | 0 | 0/10 |
| pairs-taxi | parts-512 | 157.77 | 1053.3 | 0.00 | 0 | 0/10 |
| pairs-taxi | parts-256 | 168.77 | 1099.8 | 0.00 | 0 | 0/10 |
| pairs-taxi | parts-128 | 169.13 | 1080.6 | 0.00 | 0 | 0/10 |
| pairs-taxi | tag-eight | 165.90 | 1066.0 | 0.00 | 0 | 0/10 |
| pairs-shuffled | DuckDB | 45.41 | 300.8 | 0.00 | 0 | 0/10 |
| pairs-shuffled | parts-512 | 37.53 | 254.7 | 0.00 | 0 | 0/10 |
| pairs-shuffled | parts-256 | 36.43 | 232.2 | 0.00 | 0 | 0/10 |
| pairs-shuffled | parts-128 | 32.57 | 207.7 | 0.00 | 0 | 0/10 |
| pairs-shuffled | tag-eight | 31.74 | 190.3 | 0.00 | 0 | 0/10 |
| pairs-runs | DuckDB | 17.35 | 106.8 | 0.00 | 0 | 0/10 |
| pairs-runs | parts-512 | 10.95 | 65.2 | 0.00 | 0 | 0/10 |
| pairs-runs | parts-256 | 9.24 | 52.6 | 0.00 | 0 | 0/10 |
| pairs-runs | parts-128 | 8.19 | 45.9 | 0.00 | 0 | 0/10 |
| pairs-runs | tag-eight | 7.55 | 41.2 | 0.00 | 0 | 0/10 |
| report-Q14-8 | DuckDB | 75.81 | 500.0 | 0.00 | 0 | 0/10 |
| report-Q14-8 | parts-512 | 49.61 | 250.9 | 0.00 | 0 | 0/10 |
| report-Q14-8 | parts-256 | 49.52 | 253.1 | 0.00 | 0 | 0/10 |
| report-Q14-8 | parts-128 | 49.78 | 252.1 | 0.00 | 0 | 0/10 |
| report-Q14-8 | tag-eight | 48.78 | 258.3 | 0.00 | 0 | 0/10 |
| report-Q11-8 | DuckDB | 14.55 | 76.3 | 0.00 | 0 | 0/10 |
| report-Q11-8 | parts-512 | 13.14 | 62.2 | 0.00 | 0 | 0/10 |
| report-Q11-8 | parts-256 | 11.65 | 56.1 | 0.00 | 0 | 0/10 |
| report-Q11-8 | parts-128 | 11.78 | 54.3 | 0.00 | 0 | 0/10 |
| report-Q11-8 | tag-eight | 12.03 | 59.7 | 0.00 | 0 | 0/10 |
| report-Q9-8 | DuckDB | 33.78 | 200.7 | 0.00 | 0 | 0/10 |
| report-Q9-8 | parts-512 | 27.65 | 140.5 | 0.00 | 0 | 0/10 |
| report-Q9-8 | parts-256 | 27.37 | 139.8 | 0.00 | 0 | 0/10 |
| report-Q9-8 | parts-128 | 26.28 | 134.9 | 0.00 | 0 | 0/10 |
| report-Q9-8 | tag-eight | 25.09 | 125.3 | 0.00 | 0 | 0/10 |
| report-Q14-100 | DuckDB | 954.98 | 7328.1 | 0.11 | 0 | 5/10 |
| report-Q14-100 | parts-512 | 459.11 | 3331.8 | 0.00 | 0 | 1/10 |
| report-Q14-100 | parts-256 | 464.38 | 3407.9 | 0.00 | 0 | 0/10 |
| report-Q14-100 | parts-128 | 461.55 | 3399.0 | 0.00 | 0 | 1/10 |
| report-Q14-100 | tag-eight | 478.46 | 3500.3 | 0.00 | 0 | 1/10 |
| report-Q11-100 | DuckDB | 126.97 | 945.1 | 0.00 | 0 | 1/10 |
| report-Q11-100 | parts-512 | 61.87 | 437.3 | 0.00 | 0 | 0/10 |
| report-Q11-100 | parts-256 | 57.15 | 411.2 | 0.00 | 0 | 0/10 |
| report-Q11-100 | parts-128 | 56.04 | 405.8 | 0.00 | 0 | 0/10 |
| report-Q11-100 | tag-eight | 58.31 | 425.3 | 0.00 | 0 | 0/10 |
| report-Q9-100 | DuckDB | 515.43 | 3976.2 | 0.00 | 0 | 0/10 |
| report-Q9-100 | parts-512 | 236.44 | 1636.1 | 0.00 | 0 | 0/10 |
| report-Q9-100 | parts-256 | 217.44 | 1495.4 | 0.00 | 0 | 0/10 |
| report-Q9-100 | parts-128 | 225.00 | 1525.4 | 0.00 | 0 | 0/10 |
| report-Q9-100 | tag-eight | 223.97 | 1480.0 | 0.00 | 0 | 0/10 |

[parts47-b](parts47-b-stats.csv)
