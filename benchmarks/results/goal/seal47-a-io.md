### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 59.11 | 237.2 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | gap-flush | 27.67 | 130.4 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | gap-fast | 27.98 | 129.0 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | DuckDB | 33.75 | 140.1 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | gap-flush | 13.20 | 58.9 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | gap-fast | 12.82 | 57.7 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | DuckDB | 438.98 | 3338.6 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | gap-flush | 265.77 | 1925.1 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | gap-fast | 260.15 | 1864.4 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | DuckDB | 472.39 | 3651.8 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | gap-flush | 331.83 | 2395.0 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | gap-fast | 249.53 | 1821.1 | 0.00 | 0 | 0/6 |
| report-Q14-100 | DuckDB | 967.20 | 7481.4 | 0.00 | 0 | 2/6 |
| report-Q14-100 | gap-flush | 545.69 | 3963.7 | 0.00 | 0 | 0/6 |
| report-Q14-100 | gap-fast | 469.25 | 3456.9 | 0.00 | 0 | 0/6 |
| report-Q15-100 | DuckDB | 555.41 | 4267.9 | 0.00 | 0 | 0/6 |
| report-Q15-100 | gap-flush | 414.71 | 3048.5 | 0.00 | 0 | 0/6 |
| report-Q15-100 | gap-fast | 390.87 | 2910.2 | 0.00 | 0 | 0/6 |
| phrases8 | DuckDB | 37.17 | 231.7 | 0.00 | 0 | 0/6 |
| phrases8 | gap-flush | 28.57 | 151.3 | 0.00 | 0 | 0/6 |
| phrases8 | gap-fast | 28.07 | 151.7 | 0.00 | 0 | 0/6 |
| top8 | DuckDB | 39.62 | 252.8 | 0.00 | 0 | 0/6 |
| top8 | gap-flush | 32.49 | 157.5 | 0.00 | 0 | 0/6 |
| top8 | gap-fast | 32.53 | 158.2 | 0.00 | 0 | 0/6 |
| exact-URL-8 | DuckDB | 152.29 | 1038.3 | 0.00 | 0 | 0/6 |
| exact-URL-8 | gap-flush | 122.10 | 756.7 | 0.00 | 0 | 0/6 |
| exact-URL-8 | gap-fast | 113.67 | 695.9 | 0.00 | 0 | 0/6 |
| exact-Title-8 | DuckDB | 178.49 | 1187.9 | 0.00 | 0 | 0/6 |
| exact-Title-8 | gap-flush | 127.90 | 766.3 | 0.00 | 0 | 0/6 |
| exact-Title-8 | gap-fast | 122.56 | 721.7 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | DuckDB | 208.31 | 1422.0 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | gap-flush | 165.00 | 1052.7 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | gap-fast | 142.48 | 765.6 | 0.00 | 0 | 0/6 |
| short-be3-group | DuckDB | 4.24 | 16.0 | 0.00 | 0 | 0/6 |
| short-be3-group | gap-flush | 2.89 | 15.1 | 0.00 | 0 | 0/6 |
| short-be3-group | gap-fast | 2.75 | 15.3 | 0.00 | 0 | 0/6 |
| short-be7-group | DuckDB | 3.75 | 15.8 | 0.00 | 0 | 0/6 |
| short-be7-group | gap-flush | 2.60 | 15.1 | 0.00 | 0 | 0/6 |
| short-be7-group | gap-fast | 2.62 | 15.3 | 0.00 | 0 | 0/6 |
| self-hot-group | DuckDB | 18.22 | 121.5 | 0.00 | 0 | 0/6 |
| self-hot-group | gap-flush | 13.48 | 95.2 | 0.00 | 0 | 0/6 |
| self-hot-group | gap-fast | 12.86 | 89.7 | 0.00 | 0 | 0/6 |
| self-many-group | DuckDB | 49.70 | 331.7 | 0.00 | 0 | 0/6 |
| self-many-group | gap-flush | 56.00 | 384.3 | 0.00 | 0 | 0/6 |
| self-many-group | gap-fast | 54.31 | 375.1 | 0.00 | 0 | 0/6 |
| self-spread-group | DuckDB | 21.50 | 140.2 | 0.00 | 0 | 0/6 |
| self-spread-group | gap-flush | 12.83 | 87.2 | 0.00 | 0 | 0/6 |
| self-spread-group | gap-fast | 13.34 | 87.9 | 0.00 | 0 | 0/6 |
| self-many-exact | DuckDB | 42.85 | 297.8 | 0.00 | 0 | 0/6 |
| self-many-exact | gap-flush | 32.60 | 225.9 | 0.00 | 0 | 0/6 |
| self-many-exact | gap-fast | 42.79 | 302.3 | 0.00 | 0 | 0/6 |
| short-collisions-exact | DuckDB | 3.15 | 12.1 | 0.00 | 0 | 0/6 |
| short-collisions-exact | gap-flush | 2.64 | 15.7 | 0.00 | 0 | 0/6 |
| short-collisions-exact | gap-fast | 2.61 | 15.7 | 0.00 | 0 | 0/6 |
| large-8-exact | DuckDB | 84.83 | 634.3 | 0.00 | 0 | 0/6 |
| large-8-exact | gap-flush | 135.29 | 930.4 | 0.00 | 0 | 0/6 |
| large-8-exact | gap-fast | 169.53 | 1163.4 | 0.00 | 0 | 0/6 |
| large-17-group | DuckDB | 243.34 | 1882.3 | 0.00 | 0 | 0/6 |
| large-17-group | gap-flush | 450.59 | 3320.7 | 0.00 | 0 | 0/6 |
| large-17-group | gap-fast | 392.34 | 2872.9 | 0.00 | 0 | 0/6 |

[seal47-a](seal47-a-stats.csv)
