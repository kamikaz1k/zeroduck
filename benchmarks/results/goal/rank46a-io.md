### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 58.29 | 229.5 | 0.00 | 0 | 0/9 |
| Q37 URL ranking | rank-split | 27.42 | 124.0 | 0.00 | 0 | 0/9 |
| Q37 URL ranking | v45 | 31.53 | 147.6 | 0.00 | 0 | 0/9 |
| Q38 Title ranking | DuckDB | 34.55 | 149.3 | 0.00 | 0 | 0/9 |
| Q38 Title ranking | rank-split | 12.47 | 56.4 | 0.00 | 0 | 0/9 |
| Q38 Title ranking | v45 | 12.81 | 57.0 | 0.00 | 0 | 0/9 |
| Q13 phrase ranking | DuckDB | 390.79 | 2998.1 | 0.00 | 0 | 0/9 |
| Q13 phrase ranking | rank-split | 273.21 | 1947.2 | 0.00 | 0 | 0/9 |
| Q13 phrase ranking | v45 | 291.42 | 1866.0 | 0.00 | 0 | 0/9 |
| top8 | DuckDB | 41.29 | 265.5 | 0.00 | 0 | 0/9 |
| top8 | rank-split | 37.44 | 200.2 | 0.00 | 0 | 0/9 |
| top8 | v45 | 36.03 | 185.0 | 0.00 | 0 | 0/9 |
| phrases8 | DuckDB | 35.52 | 223.1 | 0.00 | 0 | 0/9 |
| phrases8 | rank-split | 30.98 | 159.2 | 0.00 | 0 | 0/9 |
| phrases8 | v45 | 30.47 | 158.5 | 0.00 | 0 | 0/9 |
| report-Q14-8 | DuckDB | 82.83 | 557.0 | 0.00 | 0 | 1/9 |
| report-Q14-8 | rank-split | 55.90 | 274.3 | 0.00 | 0 | 0/9 |
| report-Q14-8 | v45 | 56.77 | 305.1 | 0.00 | 0 | 0/9 |
| report-Q15-8 | DuckDB | 61.57 | 397.0 | 0.00 | 0 | 0/9 |
| report-Q15-8 | rank-split | 55.73 | 291.5 | 0.00 | 0 | 0/9 |
| report-Q15-8 | v45 | 55.81 | 314.1 | 0.00 | 0 | 0/9 |
| many-dense-NONE-group | DuckDB | 39.70 | 280.4 | 0.00 | 0 | 0/9 |
| many-dense-NONE-group | rank-split | 62.75 | 444.4 | 0.00 | 0 | 0/9 |
| many-dense-NONE-group | v45 | 60.60 | 438.0 | 0.00 | 0 | 0/9 |
| many-dense-SNAPPY-group | DuckDB | 42.73 | 299.7 | 0.00 | 0 | 0/9 |
| many-dense-SNAPPY-group | rank-split | 64.25 | 462.1 | 0.00 | 0 | 0/9 |
| many-dense-SNAPPY-group | v45 | 63.86 | 461.6 | 0.00 | 0 | 0/9 |
| self-dict-group | DuckDB | 5.67 | 29.3 | 0.00 | 0 | 0/9 |
| self-dict-group | rank-split | 3.65 | 24.0 | 0.00 | 0 | 0/9 |
| self-dict-group | v45 | 3.62 | 23.5 | 0.00 | 0 | 0/9 |
| self-many-group | DuckDB | 39.37 | 271.7 | 0.00 | 0 | 0/9 |
| self-many-group | rank-split | 41.77 | 287.6 | 0.00 | 0 | 0/9 |
| self-many-group | v45 | 41.92 | 287.9 | 0.00 | 0 | 0/9 |
| self-spread-group | DuckDB | 19.38 | 130.8 | 0.00 | 0 | 0/9 |
| self-spread-group | rank-split | 14.09 | 100.0 | 0.00 | 0 | 0/9 |
| self-spread-group | v45 | 14.42 | 97.3 | 0.00 | 0 | 0/9 |
| report-Q14-100 | DuckDB | 928.74 | 7203.7 | 0.22 | 0 | 5/9 |
| report-Q14-100 | rank-split | 433.71 | 3093.2 | 0.00 | 0 | 0/9 |
| report-Q14-100 | v45 | 468.83 | 3167.4 | 0.00 | 0 | 0/9 |
| report-Q15-100 | DuckDB | 622.41 | 4717.0 | 0.00 | 0 | 0/9 |
| report-Q15-100 | rank-split | 441.06 | 3218.1 | 0.00 | 0 | 0/9 |
| report-Q15-100 | v45 | 453.92 | 3125.1 | 0.00 | 0 | 0/9 |

[rank46a](rank46a-stats.csv)
