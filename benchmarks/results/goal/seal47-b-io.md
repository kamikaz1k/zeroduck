### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 55.45 | 222.9 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | gap-flush | 27.08 | 125.5 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | gap-fast | 26.82 | 122.0 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | DuckDB | 38.23 | 151.6 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | gap-flush | 15.11 | 68.5 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | gap-fast | 14.86 | 65.3 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | DuckDB | 421.19 | 3194.2 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | gap-flush | 286.55 | 2102.0 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | gap-fast | 262.58 | 1910.5 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | DuckDB | 401.02 | 3068.6 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | gap-flush | 281.60 | 2066.7 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | gap-fast | 263.02 | 1932.7 | 0.00 | 0 | 0/6 |
| large-17-group | DuckDB | 253.06 | 1945.6 | 0.00 | 0 | 0/6 |
| large-17-group | gap-flush | 415.07 | 3008.0 | 0.00 | 0 | 0/6 |
| large-17-group | gap-fast | 596.91 | 4452.4 | 0.00 | 0 | 0/6 |
| large-8-exact | DuckDB | 76.72 | 574.3 | 0.00 | 0 | 0/6 |
| large-8-exact | gap-flush | 121.22 | 849.3 | 0.00 | 0 | 0/6 |
| large-8-exact | gap-fast | 123.28 | 846.8 | 0.00 | 0 | 0/6 |
| short-collisions-exact | DuckDB | 2.99 | 11.1 | 0.00 | 0 | 0/6 |
| short-collisions-exact | gap-flush | 2.65 | 15.6 | 0.00 | 0 | 0/6 |
| short-collisions-exact | gap-fast | 2.64 | 15.6 | 0.00 | 0 | 0/6 |
| self-many-exact | DuckDB | 35.85 | 240.5 | 0.00 | 0 | 0/6 |
| self-many-exact | gap-flush | 27.64 | 197.1 | 0.00 | 0 | 0/6 |
| self-many-exact | gap-fast | 27.52 | 193.3 | 0.00 | 0 | 0/6 |
| self-spread-group | DuckDB | 22.31 | 146.1 | 0.00 | 0 | 0/6 |
| self-spread-group | gap-flush | 15.08 | 102.3 | 0.00 | 0 | 0/6 |
| self-spread-group | gap-fast | 14.43 | 97.0 | 0.00 | 0 | 0/6 |
| self-many-group | DuckDB | 40.18 | 281.4 | 0.00 | 0 | 0/6 |
| self-many-group | gap-flush | 48.50 | 327.6 | 0.00 | 0 | 0/6 |
| self-many-group | gap-fast | 48.34 | 329.9 | 0.00 | 0 | 0/6 |
| self-hot-group | DuckDB | 21.09 | 133.0 | 0.00 | 0 | 0/6 |
| self-hot-group | gap-flush | 14.64 | 101.3 | 0.00 | 0 | 0/6 |
| self-hot-group | gap-fast | 14.29 | 99.8 | 0.00 | 0 | 0/6 |
| short-be7-group | DuckDB | 6.04 | 23.6 | 0.00 | 0 | 0/6 |
| short-be7-group | gap-flush | 3.79 | 19.6 | 0.00 | 0 | 0/6 |
| short-be7-group | gap-fast | 3.68 | 19.3 | 0.00 | 0 | 0/6 |
| short-be3-group | DuckDB | 5.02 | 20.0 | 0.00 | 0 | 0/6 |
| short-be3-group | gap-flush | 3.31 | 17.7 | 0.00 | 0 | 0/6 |
| short-be3-group | gap-fast | 3.33 | 17.5 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | DuckDB | 147.40 | 1009.7 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | gap-flush | 111.29 | 685.0 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | gap-fast | 106.76 | 649.0 | 0.00 | 0 | 0/6 |
| exact-Title-8 | DuckDB | 173.40 | 1171.1 | 0.00 | 0 | 0/6 |
| exact-Title-8 | gap-flush | 124.47 | 772.7 | 0.00 | 0 | 0/6 |
| exact-Title-8 | gap-fast | 122.40 | 742.4 | 0.00 | 0 | 0/6 |
| exact-URL-8 | DuckDB | 157.73 | 1078.2 | 0.00 | 0 | 0/6 |
| exact-URL-8 | gap-flush | 166.22 | 1065.0 | 0.00 | 0 | 0/6 |
| exact-URL-8 | gap-fast | 135.34 | 812.5 | 0.00 | 0 | 0/6 |
| top8 | DuckDB | 40.84 | 256.4 | 0.00 | 0 | 0/6 |
| top8 | gap-flush | 32.86 | 159.4 | 0.00 | 0 | 0/6 |
| top8 | gap-fast | 33.33 | 162.0 | 0.00 | 0 | 0/6 |
| phrases8 | DuckDB | 38.63 | 242.9 | 0.00 | 0 | 0/6 |
| phrases8 | gap-flush | 29.92 | 161.8 | 0.00 | 0 | 0/6 |
| phrases8 | gap-fast | 29.00 | 153.2 | 0.00 | 0 | 0/6 |
| report-Q15-100 | DuckDB | 820.37 | 6270.3 | 0.00 | 0 | 0/6 |
| report-Q15-100 | gap-flush | 498.24 | 3757.9 | 0.00 | 0 | 0/6 |
| report-Q15-100 | gap-fast | 688.98 | 5183.4 | 0.00 | 0 | 0/6 |
| report-Q14-100 | DuckDB | 1047.13 | 7970.5 | 0.00 | 0 | 0/6 |
| report-Q14-100 | gap-flush | 429.81 | 3174.6 | 0.00 | 0 | 0/6 |
| report-Q14-100 | gap-fast | 498.45 | 3638.7 | 0.00 | 0 | 0/6 |

[seal47-b](seal47-b-stats.csv)
