### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 58.09 | 227.9 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | gap-flush | 27.33 | 128.0 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | gap-fast | 27.58 | 126.3 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | DuckDB | 34.78 | 146.8 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | gap-flush | 13.50 | 59.8 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | gap-fast | 13.54 | 60.4 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | DuckDB | 433.02 | 3278.7 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | gap-flush | 267.26 | 1943.9 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | gap-fast | 260.15 | 1865.2 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | DuckDB | 428.74 | 3256.2 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | gap-flush | 293.79 | 2162.9 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | gap-fast | 258.48 | 1866.3 | 0.00 | 0 | 0/12 |
| report-Q14-100 | DuckDB | 1035.61 | 7905.3 | 0.00 | 0 | 2/12 |
| report-Q14-100 | gap-flush | 457.83 | 3389.6 | 0.00 | 0 | 0/12 |
| report-Q14-100 | gap-fast | 469.25 | 3456.9 | 0.00 | 0 | 0/12 |
| report-Q15-100 | DuckDB | 642.38 | 4929.9 | 0.00 | 0 | 0/12 |
| report-Q15-100 | gap-flush | 447.35 | 3307.9 | 0.00 | 0 | 0/12 |
| report-Q15-100 | gap-fast | 528.11 | 3903.9 | 0.00 | 0 | 0/12 |
| phrases8 | DuckDB | 37.50 | 234.2 | 0.00 | 0 | 0/12 |
| phrases8 | gap-flush | 29.36 | 159.2 | 0.00 | 0 | 0/12 |
| phrases8 | gap-fast | 28.18 | 151.7 | 0.00 | 0 | 0/12 |
| top8 | DuckDB | 40.21 | 253.4 | 0.00 | 0 | 0/12 |
| top8 | gap-flush | 32.69 | 158.8 | 0.00 | 0 | 0/12 |
| top8 | gap-fast | 32.79 | 159.9 | 0.00 | 0 | 0/12 |
| exact-URL-8 | DuckDB | 155.27 | 1059.2 | 0.00 | 0 | 0/12 |
| exact-URL-8 | gap-flush | 125.48 | 795.3 | 0.00 | 0 | 0/12 |
| exact-URL-8 | gap-fast | 123.12 | 769.6 | 0.00 | 0 | 0/12 |
| exact-Title-8 | DuckDB | 176.06 | 1183.0 | 0.00 | 0 | 0/12 |
| exact-Title-8 | gap-flush | 124.47 | 769.3 | 0.00 | 0 | 0/12 |
| exact-Title-8 | gap-fast | 122.40 | 738.9 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | DuckDB | 161.82 | 1089.0 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | gap-flush | 113.47 | 697.6 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | gap-fast | 116.19 | 664.0 | 0.00 | 0 | 0/12 |
| short-be3-group | DuckDB | 4.62 | 17.2 | 0.00 | 0 | 0/12 |
| short-be3-group | gap-flush | 3.15 | 16.6 | 0.00 | 0 | 0/12 |
| short-be3-group | gap-fast | 3.08 | 16.3 | 0.00 | 0 | 0/12 |
| short-be7-group | DuckDB | 4.74 | 19.1 | 0.00 | 0 | 0/12 |
| short-be7-group | gap-flush | 3.13 | 17.4 | 0.00 | 0 | 0/12 |
| short-be7-group | gap-fast | 3.20 | 16.3 | 0.00 | 0 | 0/12 |
| self-hot-group | DuckDB | 19.48 | 126.6 | 0.00 | 0 | 0/12 |
| self-hot-group | gap-flush | 13.96 | 97.9 | 0.00 | 0 | 0/12 |
| self-hot-group | gap-fast | 13.75 | 95.4 | 0.00 | 0 | 0/12 |
| self-many-group | DuckDB | 41.55 | 284.4 | 0.00 | 0 | 0/12 |
| self-many-group | gap-flush | 49.54 | 340.4 | 0.00 | 0 | 0/12 |
| self-many-group | gap-fast | 50.54 | 343.7 | 0.00 | 0 | 0/12 |
| self-spread-group | DuckDB | 22.31 | 145.8 | 0.00 | 0 | 0/12 |
| self-spread-group | gap-flush | 14.27 | 95.7 | 0.00 | 0 | 0/12 |
| self-spread-group | gap-fast | 13.87 | 91.9 | 0.00 | 0 | 0/12 |
| self-many-exact | DuckDB | 40.18 | 274.4 | 0.00 | 0 | 0/12 |
| self-many-exact | gap-flush | 30.28 | 206.9 | 0.00 | 0 | 0/12 |
| self-many-exact | gap-fast | 30.54 | 209.3 | 0.00 | 0 | 0/12 |
| short-collisions-exact | DuckDB | 3.11 | 11.4 | 0.00 | 0 | 0/12 |
| short-collisions-exact | gap-flush | 2.64 | 15.7 | 0.00 | 0 | 0/12 |
| short-collisions-exact | gap-fast | 2.63 | 15.7 | 0.00 | 0 | 0/12 |
| large-8-exact | DuckDB | 81.81 | 616.4 | 0.00 | 0 | 0/12 |
| large-8-exact | gap-flush | 127.49 | 880.2 | 0.00 | 0 | 0/12 |
| large-8-exact | gap-fast | 140.31 | 972.2 | 0.00 | 0 | 0/12 |
| large-17-group | DuckDB | 250.97 | 1945.6 | 0.00 | 0 | 0/12 |
| large-17-group | gap-flush | 438.81 | 3205.7 | 0.00 | 0 | 0/12 |
| large-17-group | gap-fast | 398.93 | 2895.8 | 0.00 | 0 | 0/12 |

[seal47-a](seal47-a-stats.csv) · [seal47-b](seal47-b-stats.csv)
