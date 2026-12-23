### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 57.24 | 229.8 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | rank-head | 28.29 | 135.7 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | v47 | 29.32 | 145.3 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | DuckDB | 36.02 | 151.9 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | rank-head | 13.95 | 64.2 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | v47 | 14.78 | 66.2 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | DuckDB | 411.16 | 3126.7 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | rank-head | 254.88 | 1832.5 | 0.00 | 0 | 2/24 |
| Q6 distinct phrases | v47 | 257.46 | 1868.1 | 0.00 | 0 | 1/24 |
| Q13 phrase ranking | DuckDB | 480.33 | 3698.4 | 0.00 | 0 | 1/24 |
| Q13 phrase ranking | rank-head | 294.57 | 2130.9 | 0.00 | 0 | 1/24 |
| Q13 phrase ranking | v47 | 290.92 | 2100.8 | 0.00 | 0 | 1/24 |
| top8 | DuckDB | 44.07 | 283.2 | 0.00 | 0 | 0/24 |
| top8 | rank-head | 33.74 | 172.6 | 0.00 | 0 | 0/24 |
| top8 | v47 | 34.92 | 177.5 | 0.00 | 0 | 0/24 |
| self-hot-group | DuckDB | 23.13 | 145.0 | 0.00 | 0 | 0/24 |
| self-hot-group | rank-head | 14.90 | 95.8 | 0.00 | 0 | 0/24 |
| self-hot-group | v47 | 14.87 | 95.9 | 0.00 | 0 | 0/24 |
| self-dict-group | DuckDB | 8.07 | 38.6 | 0.00 | 0 | 0/24 |
| self-dict-group | rank-head | 4.60 | 26.6 | 0.00 | 0 | 0/24 |
| self-dict-group | v47 | 4.62 | 27.0 | 0.00 | 0 | 0/24 |
| self-spread-group | DuckDB | 21.01 | 138.7 | 0.00 | 0 | 0/24 |
| self-spread-group | rank-head | 15.26 | 103.4 | 0.00 | 0 | 0/24 |
| self-spread-group | v47 | 14.88 | 98.7 | 0.00 | 0 | 0/24 |
| self-many-group | DuckDB | 49.34 | 333.2 | 0.00 | 0 | 0/24 |
| self-many-group | rank-head | 56.71 | 384.8 | 0.00 | 0 | 0/24 |
| self-many-group | v47 | 54.62 | 371.9 | 0.00 | 0 | 0/24 |
| equal-none-border-group | DuckDB | 6.26 | 27.4 | 0.00 | 0 | 0/24 |
| equal-none-border-group | rank-head | 6.94 | 41.0 | 0.00 | 0 | 0/24 |
| equal-none-border-group | v47 | 7.19 | 40.6 | 0.00 | 0 | 0/24 |
| equal-snappy-medium-group | DuckDB | 6.09 | 27.4 | 0.00 | 0 | 0/24 |
| equal-snappy-medium-group | rank-head | 6.71 | 43.2 | 0.00 | 0 | 0/24 |
| equal-snappy-medium-group | v47 | 6.74 | 43.1 | 0.00 | 0 | 0/24 |
| equal-none-longer-group | DuckDB | 11.86 | 59.8 | 0.00 | 0 | 0/24 |
| equal-none-longer-group | rank-head | 9.05 | 55.4 | 0.00 | 0 | 0/24 |
| equal-none-longer-group | v47 | 9.09 | 54.6 | 0.00 | 0 | 0/24 |
| short-be16-group | DuckDB | 4.96 | 19.1 | 0.00 | 0 | 0/24 |
| short-be16-group | rank-head | 6.08 | 37.0 | 0.00 | 0 | 0/24 |
| short-be16-group | v47 | 6.07 | 36.7 | 0.00 | 0 | 0/24 |
| short-collisions-group | DuckDB | 3.28 | 11.7 | 0.00 | 0 | 0/24 |
| short-collisions-group | rank-head | 3.88 | 25.1 | 0.00 | 0 | 0/24 |
| short-collisions-group | v47 | 3.79 | 25.2 | 0.00 | 0 | 0/24 |
| many-dense-SNAPPY-group | DuckDB | 47.67 | 322.6 | 0.00 | 0 | 0/24 |
| many-dense-SNAPPY-group | rank-head | 86.50 | 602.7 | 0.00 | 0 | 0/24 |
| many-dense-SNAPPY-group | v47 | 85.33 | 595.7 | 0.00 | 0 | 0/24 |
| URL-sparse-SNAPPY-group | DuckDB | 36.12 | 242.3 | 0.00 | 0 | 0/24 |
| URL-sparse-SNAPPY-group | rank-head | 30.14 | 199.1 | 0.00 | 0 | 0/24 |
| URL-sparse-SNAPPY-group | v47 | 30.56 | 201.3 | 0.00 | 0 | 0/24 |
| Title-dense-SNAPPY-group | DuckDB | 95.52 | 650.7 | 0.00 | 0 | 0/24 |
| Title-dense-SNAPPY-group | rank-head | 87.62 | 610.9 | 0.00 | 0 | 0/24 |
| Title-dense-SNAPPY-group | v47 | 84.41 | 586.7 | 0.00 | 0 | 0/24 |
| large-17-group | DuckDB | 250.68 | 1939.5 | 0.00 | 0 | 0/24 |
| large-17-group | rank-head | 427.81 | 3114.5 | 0.00 | 0 | 0/24 |
| large-17-group | v47 | 448.69 | 3294.4 | 0.00 | 0 | 0/24 |
| report-Q14-100 | DuckDB | 1101.63 | 8526.0 | 0.57 | 0 | 17/24 |
| report-Q14-100 | rank-head | 465.28 | 3319.7 | 0.00 | 0 | 0/24 |
| report-Q14-100 | v47 | 486.21 | 3568.4 | 0.00 | 0 | 0/24 |
| report-Q15-100 | DuckDB | 614.90 | 4708.1 | 0.00 | 0 | 0/24 |
| report-Q15-100 | rank-head | 380.10 | 2741.6 | 0.00 | 0 | 0/24 |
| report-Q15-100 | v47 | 371.18 | 2687.4 | 0.00 | 0 | 0/24 |
| report-Q9-8 | DuckDB | 33.98 | 205.9 | 0.00 | 0 | 0/24 |
| report-Q9-8 | rank-head | 26.51 | 132.8 | 0.00 | 0 | 0/24 |
| report-Q9-8 | v47 | 26.56 | 133.5 | 0.00 | 0 | 0/24 |
| exact-URL-8 | DuckDB | 154.28 | 1051.7 | 0.00 | 0 | 0/24 |
| exact-URL-8 | rank-head | 113.49 | 679.8 | 0.00 | 0 | 0/24 |
| exact-URL-8 | v47 | 113.59 | 679.5 | 0.00 | 0 | 0/24 |
| users8 | DuckDB | 23.49 | 140.9 | 0.00 | 0 | 0/24 |
| users8 | rank-head | 9.20 | 50.7 | 0.00 | 0 | 0/24 |
| users8 | v47 | 9.61 | 51.3 | 0.00 | 0 | 0/24 |

[head48-a](head48-a-stats.csv) · [head48-b](head48-b-stats.csv)
