### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 57.20 | 224.3 | 0.00 | 0 | 0/9 |
| Q37 URL ranking | rank-split | 26.23 | 123.3 | 0.00 | 0 | 0/9 |
| Q37 URL ranking | v45 | 26.62 | 121.9 | 0.00 | 0 | 0/9 |
| Q38 Title ranking | DuckDB | 34.45 | 145.3 | 0.00 | 0 | 0/9 |
| Q38 Title ranking | rank-split | 13.37 | 58.6 | 0.00 | 0 | 0/9 |
| Q38 Title ranking | v45 | 13.18 | 59.2 | 0.00 | 0 | 0/9 |
| Q13 phrase ranking | DuckDB | 381.88 | 2947.8 | 0.00 | 0 | 0/9 |
| Q13 phrase ranking | rank-split | 265.86 | 1884.5 | 0.00 | 0 | 0/9 |
| Q13 phrase ranking | v45 | 293.85 | 1955.7 | 0.00 | 0 | 0/9 |
| report-Q15-100 | DuckDB | 532.79 | 4107.2 | 0.00 | 0 | 0/9 |
| report-Q15-100 | rank-split | 422.05 | 3067.5 | 0.00 | 0 | 0/9 |
| report-Q15-100 | v45 | 456.99 | 3118.7 | 0.00 | 0 | 0/9 |
| report-Q14-100 | DuckDB | 856.97 | 6604.2 | 7.69 | 0 | 8/9 |
| report-Q14-100 | rank-split | 454.62 | 3186.5 | 0.00 | 0 | 1/9 |
| report-Q14-100 | v45 | 469.23 | 3202.1 | 0.00 | 0 | 2/9 |
| self-spread-group | DuckDB | 17.34 | 115.8 | 0.00 | 0 | 0/9 |
| self-spread-group | rank-split | 12.40 | 86.6 | 0.00 | 0 | 0/9 |
| self-spread-group | v45 | 12.52 | 86.8 | 0.00 | 0 | 0/9 |
| self-many-group | DuckDB | 45.40 | 302.0 | 0.00 | 0 | 0/9 |
| self-many-group | rank-split | 52.21 | 354.7 | 0.00 | 0 | 0/9 |
| self-many-group | v45 | 46.83 | 302.6 | 0.00 | 0 | 0/9 |
| self-dict-group | DuckDB | 12.72 | 54.6 | 0.00 | 0 | 0/9 |
| self-dict-group | rank-split | 6.10 | 29.5 | 0.00 | 0 | 0/9 |
| self-dict-group | v45 | 6.70 | 33.2 | 0.00 | 0 | 0/9 |
| many-dense-SNAPPY-group | DuckDB | 41.34 | 289.3 | 0.00 | 0 | 0/9 |
| many-dense-SNAPPY-group | rank-split | 69.43 | 487.0 | 0.00 | 0 | 0/9 |
| many-dense-SNAPPY-group | v45 | 73.69 | 489.4 | 0.00 | 0 | 0/9 |
| many-dense-NONE-group | DuckDB | 39.92 | 277.1 | 0.00 | 0 | 0/9 |
| many-dense-NONE-group | rank-split | 62.65 | 440.7 | 0.00 | 0 | 0/9 |
| many-dense-NONE-group | v45 | 60.89 | 438.2 | 0.00 | 0 | 0/9 |
| report-Q15-8 | DuckDB | 58.63 | 389.2 | 0.00 | 0 | 0/9 |
| report-Q15-8 | rank-split | 57.40 | 304.4 | 0.00 | 0 | 0/9 |
| report-Q15-8 | v45 | 55.70 | 296.8 | 0.00 | 0 | 0/9 |
| report-Q14-8 | DuckDB | 72.59 | 483.8 | 0.00 | 0 | 0/9 |
| report-Q14-8 | rank-split | 51.65 | 259.6 | 0.00 | 0 | 0/9 |
| report-Q14-8 | v45 | 52.27 | 262.1 | 0.00 | 0 | 0/9 |
| phrases8 | DuckDB | 41.62 | 276.4 | 0.00 | 0 | 0/9 |
| phrases8 | rank-split | 33.40 | 180.1 | 0.00 | 0 | 0/9 |
| phrases8 | v45 | 32.44 | 176.5 | 0.00 | 0 | 0/9 |
| top8 | DuckDB | 38.13 | 247.4 | 0.00 | 0 | 0/9 |
| top8 | rank-split | 35.71 | 170.4 | 0.00 | 0 | 0/9 |
| top8 | v45 | 35.56 | 167.0 | 0.00 | 0 | 0/9 |

[rank46b](rank46b-stats.csv)
