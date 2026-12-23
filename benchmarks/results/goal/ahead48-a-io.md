### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | v47 | 27.19 | 122.3 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | DuckDB | 56.13 | 223.4 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | ahead-next | 26.11 | 120.3 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | ahead-two | 27.19 | 122.4 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v47 | 13.50 | 60.0 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | DuckDB | 37.12 | 150.3 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | ahead-next | 13.03 | 58.7 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | ahead-two | 13.21 | 59.7 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | v47 | 270.44 | 1900.2 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | DuckDB | 468.60 | 3607.7 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | ahead-next | 249.39 | 1813.4 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | ahead-two | 261.54 | 1878.3 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | v47 | 346.89 | 2556.4 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | DuckDB | 611.26 | 4689.5 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | ahead-next | 334.32 | 2423.7 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | ahead-two | 324.37 | 2405.1 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v47 | 461.82 | 3338.5 | 0.00 | 0 | 0/12 |
| report-Q14-100 | DuckDB | 1027.35 | 7883.3 | 27.74 | 0 | 10/12 |
| report-Q14-100 | ahead-next | 399.07 | 2931.7 | 0.00 | 0 | 0/12 |
| report-Q14-100 | ahead-two | 391.16 | 2795.0 | 0.00 | 0 | 0/12 |
| report-Q15-100 | v47 | 455.29 | 3420.4 | 0.00 | 0 | 0/12 |
| report-Q15-100 | DuckDB | 784.94 | 6006.8 | 0.00 | 0 | 0/12 |
| report-Q15-100 | ahead-next | 422.49 | 3179.1 | 0.00 | 0 | 0/12 |
| report-Q15-100 | ahead-two | 389.17 | 2850.6 | 0.00 | 0 | 0/12 |
| phrases8 | v47 | 29.13 | 153.5 | 0.00 | 0 | 0/12 |
| phrases8 | DuckDB | 38.47 | 241.4 | 0.00 | 0 | 0/12 |
| phrases8 | ahead-next | 29.02 | 154.2 | 0.00 | 0 | 0/12 |
| phrases8 | ahead-two | 32.87 | 180.3 | 0.00 | 0 | 0/12 |
| top8 | v47 | 32.99 | 161.8 | 0.00 | 0 | 0/12 |
| top8 | DuckDB | 42.13 | 261.4 | 0.00 | 0 | 0/12 |
| top8 | ahead-next | 35.04 | 169.3 | 0.00 | 0 | 0/12 |
| top8 | ahead-two | 39.79 | 205.8 | 0.00 | 0 | 0/12 |
| exact-Title-8 | v47 | 141.93 | 857.3 | 0.00 | 0 | 0/12 |
| exact-Title-8 | DuckDB | 190.13 | 1283.5 | 0.00 | 0 | 0/12 |
| exact-Title-8 | ahead-next | 126.76 | 778.0 | 0.00 | 0 | 0/12 |
| exact-Title-8 | ahead-two | 127.25 | 763.0 | 0.00 | 0 | 0/12 |
| exact-URL-8 | v47 | 145.02 | 909.7 | 0.00 | 0 | 0/12 |
| exact-URL-8 | DuckDB | 189.97 | 1292.7 | 0.00 | 0 | 0/12 |
| exact-URL-8 | ahead-next | 121.99 | 761.1 | 0.00 | 0 | 0/12 |
| exact-URL-8 | ahead-two | 126.00 | 704.5 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | v47 | 111.18 | 668.2 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | DuckDB | 185.65 | 1271.9 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | ahead-next | 111.08 | 681.1 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | ahead-two | 113.81 | 693.1 | 0.00 | 0 | 0/12 |
| short-be3-exact | v47 | 4.21 | 11.3 | 0.00 | 0 | 0/12 |
| short-be3-exact | DuckDB | 6.20 | 21.4 | 0.00 | 0 | 0/12 |
| short-be3-exact | ahead-next | 5.12 | 15.3 | 0.00 | 0 | 0/12 |
| short-be3-exact | ahead-two | 3.00 | 10.6 | 0.00 | 0 | 0/12 |
| self-many-exact | v47 | 34.77 | 237.4 | 0.00 | 0 | 0/12 |
| self-many-exact | DuckDB | 41.86 | 287.5 | 0.00 | 0 | 0/12 |
| self-many-exact | ahead-next | 31.13 | 214.9 | 0.00 | 0 | 0/12 |
| self-many-exact | ahead-two | 31.45 | 218.7 | 0.00 | 0 | 0/12 |
| self-hot-group | v47 | 15.87 | 103.6 | 0.00 | 0 | 0/12 |
| self-hot-group | DuckDB | 24.63 | 152.5 | 0.00 | 0 | 0/12 |
| self-hot-group | ahead-next | 15.85 | 105.5 | 0.00 | 0 | 0/12 |
| self-hot-group | ahead-two | 15.48 | 108.3 | 0.00 | 0 | 0/12 |
| self-many-group | v47 | 57.67 | 396.6 | 0.00 | 0 | 0/12 |
| self-many-group | DuckDB | 53.80 | 359.2 | 0.00 | 0 | 0/12 |
| self-many-group | ahead-next | 70.35 | 470.2 | 0.00 | 0 | 0/12 |
| self-many-group | ahead-two | 56.07 | 388.2 | 0.00 | 0 | 0/12 |
| self-spread-group | v47 | 12.88 | 86.9 | 0.00 | 0 | 0/12 |
| self-spread-group | DuckDB | 20.96 | 132.6 | 0.00 | 0 | 0/12 |
| self-spread-group | ahead-next | 13.48 | 89.5 | 0.00 | 0 | 0/12 |
| self-spread-group | ahead-two | 13.45 | 92.5 | 0.00 | 0 | 0/12 |
| short-collisions-exact | v47 | 3.68 | 17.3 | 0.00 | 0 | 0/12 |
| short-collisions-exact | DuckDB | 3.56 | 12.1 | 0.00 | 0 | 0/12 |
| short-collisions-exact | ahead-next | 3.34 | 16.9 | 0.00 | 0 | 0/12 |
| short-collisions-exact | ahead-two | 3.58 | 16.5 | 0.00 | 0 | 0/12 |
| large-4-exact | v47 | 65.03 | 433.1 | 0.00 | 0 | 0/12 |
| large-4-exact | DuckDB | 59.96 | 398.9 | 0.00 | 0 | 0/12 |
| large-4-exact | ahead-next | 76.73 | 513.0 | 0.00 | 0 | 0/12 |
| large-4-exact | ahead-two | 75.85 | 487.2 | 0.00 | 0 | 0/12 |
| large-8-exact | v47 | 133.74 | 903.1 | 0.00 | 0 | 0/12 |
| large-8-exact | DuckDB | 83.53 | 619.9 | 0.00 | 0 | 0/12 |
| large-8-exact | ahead-next | 135.46 | 933.7 | 0.00 | 0 | 0/12 |
| large-8-exact | ahead-two | 107.21 | 735.5 | 0.00 | 0 | 0/12 |
| large-17-group | v47 | 405.52 | 2921.7 | 0.00 | 0 | 0/12 |
| large-17-group | DuckDB | 233.78 | 1781.7 | 0.00 | 0 | 0/12 |
| large-17-group | ahead-next | 377.11 | 2766.7 | 0.00 | 0 | 0/12 |
| large-17-group | ahead-two | 320.76 | 2309.1 | 0.00 | 0 | 0/12 |
| large-27-exact | v47 | 785.90 | 5888.5 | 0.00 | 0 | 0/12 |
| large-27-exact | DuckDB | 306.10 | 2363.4 | 0.00 | 0 | 0/12 |
| large-27-exact | ahead-next | 738.37 | 5520.6 | 0.00 | 0 | 0/12 |
| large-27-exact | ahead-two | 730.23 | 5458.8 | 0.00 | 0 | 0/12 |

[ahead48-a](ahead48-a-stats.csv)
