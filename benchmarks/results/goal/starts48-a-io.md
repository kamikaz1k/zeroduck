### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | v47 | 26.83 | 121.3 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | DuckDB | 56.70 | 216.1 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | start-one | 32.05 | 144.0 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | start-two | 27.03 | 121.5 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v47 | 13.26 | 60.7 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | DuckDB | 32.98 | 137.5 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | start-one | 13.82 | 61.5 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | start-two | 13.49 | 59.0 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | v47 | 250.15 | 1804.5 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | DuckDB | 390.64 | 3000.9 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | start-one | 237.87 | 1758.6 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | start-two | 245.13 | 1774.0 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | v47 | 278.08 | 2015.2 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | DuckDB | 442.73 | 3371.8 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | start-one | 288.14 | 2105.0 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | start-two | 271.40 | 1983.5 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v47 | 482.55 | 3520.4 | 0.00 | 0 | 3/12 |
| report-Q14-100 | DuckDB | 1177.22 | 9145.7 | 1.50 | 0 | 9/12 |
| report-Q14-100 | start-one | 470.58 | 3423.5 | 0.00 | 0 | 2/12 |
| report-Q14-100 | start-two | 427.18 | 3112.9 | 0.00 | 0 | 3/12 |
| report-Q15-100 | v47 | 550.79 | 4127.3 | 0.00 | 0 | 0/12 |
| report-Q15-100 | DuckDB | 809.05 | 6234.8 | 0.00 | 0 | 0/12 |
| report-Q15-100 | start-one | 575.84 | 4266.7 | 0.00 | 0 | 0/12 |
| report-Q15-100 | start-two | 473.13 | 3512.6 | 0.00 | 0 | 0/12 |
| phrases8 | v47 | 33.47 | 195.3 | 0.00 | 0 | 0/12 |
| phrases8 | DuckDB | 56.62 | 361.1 | 0.00 | 0 | 0/12 |
| phrases8 | start-one | 45.21 | 257.6 | 0.00 | 0 | 0/12 |
| phrases8 | start-two | 38.13 | 213.6 | 0.00 | 0 | 0/12 |
| top8 | v47 | 34.54 | 170.6 | 0.00 | 0 | 0/12 |
| top8 | DuckDB | 47.14 | 291.1 | 0.00 | 0 | 0/12 |
| top8 | start-one | 38.23 | 201.4 | 0.00 | 0 | 0/12 |
| top8 | start-two | 41.90 | 220.6 | 0.00 | 0 | 0/12 |
| exact-Title-8 | v47 | 123.99 | 743.3 | 0.00 | 0 | 0/12 |
| exact-Title-8 | DuckDB | 178.08 | 1153.4 | 0.00 | 0 | 0/12 |
| exact-Title-8 | start-one | 124.24 | 785.6 | 0.00 | 0 | 0/12 |
| exact-Title-8 | start-two | 120.58 | 750.3 | 0.00 | 0 | 0/12 |
| exact-URL-8 | v47 | 103.18 | 624.7 | 0.00 | 0 | 0/12 |
| exact-URL-8 | DuckDB | 145.45 | 978.1 | 0.00 | 0 | 0/12 |
| exact-URL-8 | start-one | 114.01 | 675.0 | 0.00 | 0 | 0/12 |
| exact-URL-8 | start-two | 105.94 | 636.0 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | v47 | 122.42 | 699.2 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | DuckDB | 162.27 | 1126.4 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | start-one | 119.61 | 730.0 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | start-two | 114.21 | 709.2 | 0.00 | 0 | 0/12 |
| short-be3-exact | v47 | 2.29 | 9.6 | 0.00 | 0 | 0/12 |
| short-be3-exact | DuckDB | 5.16 | 19.8 | 0.00 | 0 | 0/12 |
| short-be3-exact | start-one | 2.59 | 9.9 | 0.00 | 0 | 0/12 |
| short-be3-exact | start-two | 2.47 | 11.5 | 0.00 | 0 | 0/12 |
| self-many-exact | v47 | 35.08 | 230.7 | 0.00 | 0 | 0/12 |
| self-many-exact | DuckDB | 41.83 | 278.6 | 0.00 | 0 | 0/12 |
| self-many-exact | start-one | 29.12 | 200.1 | 0.00 | 0 | 0/12 |
| self-many-exact | start-two | 33.29 | 220.0 | 0.00 | 0 | 0/12 |
| self-hot-group | v47 | 16.20 | 106.2 | 0.00 | 0 | 0/12 |
| self-hot-group | DuckDB | 29.92 | 201.9 | 0.00 | 0 | 0/12 |
| self-hot-group | start-one | 13.94 | 96.4 | 0.00 | 0 | 0/12 |
| self-hot-group | start-two | 15.29 | 99.1 | 0.00 | 0 | 0/12 |
| self-many-group | v47 | 59.99 | 412.7 | 0.00 | 0 | 0/12 |
| self-many-group | DuckDB | 55.95 | 395.3 | 0.00 | 0 | 0/12 |
| self-many-group | start-one | 56.33 | 380.3 | 0.00 | 0 | 0/12 |
| self-many-group | start-two | 62.97 | 423.6 | 0.00 | 0 | 0/12 |
| self-spread-group | v47 | 13.99 | 94.1 | 0.00 | 0 | 0/12 |
| self-spread-group | DuckDB | 21.86 | 134.1 | 0.00 | 0 | 0/12 |
| self-spread-group | start-one | 13.71 | 92.4 | 0.00 | 0 | 0/12 |
| self-spread-group | start-two | 14.36 | 97.7 | 0.00 | 0 | 0/12 |
| short-collisions-exact | v47 | 3.99 | 17.5 | 0.00 | 0 | 0/12 |
| short-collisions-exact | DuckDB | 3.36 | 11.6 | 0.00 | 0 | 0/12 |
| short-collisions-exact | start-one | 3.30 | 15.5 | 0.00 | 0 | 0/12 |
| short-collisions-exact | start-two | 3.01 | 15.5 | 0.00 | 0 | 0/12 |
| large-4-exact | v47 | 69.51 | 442.9 | 0.00 | 0 | 0/12 |
| large-4-exact | DuckDB | 53.88 | 366.0 | 0.00 | 0 | 0/12 |
| large-4-exact | start-one | 70.95 | 441.1 | 0.00 | 0 | 0/12 |
| large-4-exact | start-two | 78.21 | 493.1 | 0.00 | 0 | 0/12 |
| large-8-exact | v47 | 173.14 | 1200.8 | 0.00 | 0 | 0/12 |
| large-8-exact | DuckDB | 99.91 | 720.4 | 0.00 | 0 | 0/12 |
| large-8-exact | start-one | 153.66 | 1045.9 | 0.00 | 0 | 0/12 |
| large-8-exact | start-two | 167.78 | 1160.5 | 0.00 | 0 | 0/12 |
| large-17-group | v47 | 449.36 | 3296.4 | 0.00 | 0 | 0/12 |
| large-17-group | DuckDB | 253.30 | 1940.2 | 0.00 | 0 | 0/12 |
| large-17-group | start-one | 468.01 | 3460.2 | 0.00 | 0 | 0/12 |
| large-17-group | start-two | 423.73 | 3092.7 | 0.00 | 0 | 0/12 |
| large-27-exact | v47 | 828.08 | 6243.2 | 0.00 | 0 | 0/12 |
| large-27-exact | DuckDB | 382.30 | 2923.8 | 0.00 | 0 | 0/12 |
| large-27-exact | start-one | 738.19 | 5569.3 | 0.00 | 0 | 0/12 |
| large-27-exact | start-two | 733.60 | 5485.2 | 0.00 | 0 | 0/12 |

[starts48-a](starts48-a-stats.csv)
