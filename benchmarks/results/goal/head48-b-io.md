### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 57.14 | 230.9 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | rank-head | 28.70 | 135.7 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | v47 | 30.55 | 149.3 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | DuckDB | 35.02 | 146.8 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | rank-head | 13.58 | 61.1 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v47 | 13.71 | 63.1 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | DuckDB | 493.60 | 3800.3 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | rank-head | 266.70 | 1891.6 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | v47 | 261.34 | 1881.6 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | DuckDB | 508.32 | 3883.5 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | rank-head | 317.66 | 2320.2 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | v47 | 290.92 | 2083.1 | 0.00 | 0 | 0/12 |
| users8 | DuckDB | 23.75 | 143.0 | 0.00 | 0 | 0/12 |
| users8 | rank-head | 9.60 | 52.1 | 0.00 | 0 | 0/12 |
| users8 | v47 | 9.47 | 51.1 | 0.00 | 0 | 0/12 |
| exact-URL-8 | DuckDB | 155.32 | 1058.3 | 0.00 | 0 | 0/12 |
| exact-URL-8 | rank-head | 114.46 | 679.8 | 0.00 | 0 | 0/12 |
| exact-URL-8 | v47 | 114.23 | 682.7 | 0.00 | 0 | 0/12 |
| report-Q9-8 | DuckDB | 35.86 | 222.2 | 0.00 | 0 | 0/12 |
| report-Q9-8 | rank-head | 27.96 | 138.2 | 0.00 | 0 | 0/12 |
| report-Q9-8 | v47 | 28.22 | 140.4 | 0.00 | 0 | 0/12 |
| report-Q15-100 | DuckDB | 599.84 | 4591.4 | 0.00 | 0 | 0/12 |
| report-Q15-100 | rank-head | 357.00 | 2584.8 | 0.00 | 0 | 0/12 |
| report-Q15-100 | v47 | 353.25 | 2564.5 | 0.00 | 0 | 0/12 |
| report-Q14-100 | DuckDB | 1451.92 | 11003.3 | 0.79 | 0 | 8/12 |
| report-Q14-100 | rank-head | 733.24 | 5488.6 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v47 | 788.91 | 5910.2 | 0.00 | 0 | 0/12 |
| large-17-group | DuckDB | 295.60 | 2264.9 | 0.00 | 0 | 0/12 |
| large-17-group | rank-head | 467.69 | 3413.4 | 0.00 | 0 | 0/12 |
| large-17-group | v47 | 493.36 | 3566.2 | 0.00 | 0 | 0/12 |
| Title-dense-SNAPPY-group | DuckDB | 89.99 | 613.3 | 0.00 | 0 | 0/12 |
| Title-dense-SNAPPY-group | rank-head | 83.84 | 583.3 | 0.00 | 0 | 0/12 |
| Title-dense-SNAPPY-group | v47 | 84.41 | 586.7 | 0.00 | 0 | 0/12 |
| URL-sparse-SNAPPY-group | DuckDB | 35.88 | 240.4 | 0.00 | 0 | 0/12 |
| URL-sparse-SNAPPY-group | rank-head | 29.46 | 197.8 | 0.00 | 0 | 0/12 |
| URL-sparse-SNAPPY-group | v47 | 31.14 | 204.6 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | DuckDB | 59.23 | 404.8 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | rank-head | 88.56 | 614.1 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | v47 | 83.77 | 580.7 | 0.00 | 0 | 0/12 |
| short-collisions-group | DuckDB | 3.30 | 12.0 | 0.00 | 0 | 0/12 |
| short-collisions-group | rank-head | 3.92 | 25.4 | 0.00 | 0 | 0/12 |
| short-collisions-group | v47 | 4.18 | 25.6 | 0.00 | 0 | 0/12 |
| short-be16-group | DuckDB | 5.51 | 23.0 | 0.00 | 0 | 0/12 |
| short-be16-group | rank-head | 6.80 | 40.4 | 0.00 | 0 | 0/12 |
| short-be16-group | v47 | 6.47 | 37.5 | 0.00 | 0 | 0/12 |
| equal-none-longer-group | DuckDB | 11.52 | 59.4 | 0.00 | 0 | 0/12 |
| equal-none-longer-group | rank-head | 9.00 | 54.6 | 0.00 | 0 | 0/12 |
| equal-none-longer-group | v47 | 8.94 | 54.6 | 0.00 | 0 | 0/12 |
| equal-snappy-medium-group | DuckDB | 5.92 | 27.1 | 0.00 | 0 | 0/12 |
| equal-snappy-medium-group | rank-head | 6.83 | 43.2 | 0.00 | 0 | 0/12 |
| equal-snappy-medium-group | v47 | 6.67 | 43.4 | 0.00 | 0 | 0/12 |
| equal-none-border-group | DuckDB | 6.89 | 31.7 | 0.00 | 0 | 0/12 |
| equal-none-border-group | rank-head | 8.80 | 53.8 | 0.00 | 0 | 0/12 |
| equal-none-border-group | v47 | 10.18 | 61.4 | 0.00 | 0 | 0/12 |
| self-many-group | DuckDB | 49.34 | 333.2 | 0.00 | 0 | 0/12 |
| self-many-group | rank-head | 56.90 | 384.8 | 0.00 | 0 | 0/12 |
| self-many-group | v47 | 53.11 | 356.7 | 0.00 | 0 | 0/12 |
| self-spread-group | DuckDB | 27.57 | 174.3 | 0.00 | 0 | 0/12 |
| self-spread-group | rank-head | 17.51 | 120.8 | 0.00 | 0 | 0/12 |
| self-spread-group | v47 | 17.01 | 102.2 | 0.00 | 0 | 0/12 |
| self-dict-group | DuckDB | 9.11 | 40.9 | 0.00 | 0 | 0/12 |
| self-dict-group | rank-head | 5.12 | 25.3 | 0.00 | 0 | 0/12 |
| self-dict-group | v47 | 5.61 | 26.1 | 0.00 | 0 | 0/12 |
| self-hot-group | DuckDB | 28.10 | 169.1 | 0.00 | 0 | 0/12 |
| self-hot-group | rank-head | 15.24 | 95.3 | 0.00 | 0 | 0/12 |
| self-hot-group | v47 | 16.00 | 103.0 | 0.00 | 0 | 0/12 |
| top8 | DuckDB | 49.53 | 319.0 | 0.00 | 0 | 0/12 |
| top8 | rank-head | 34.33 | 176.2 | 0.00 | 0 | 0/12 |
| top8 | v47 | 36.35 | 180.7 | 0.00 | 0 | 0/12 |

[head48-b](head48-b-stats.csv)
