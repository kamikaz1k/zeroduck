### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | v47 | 26.45 | 121.0 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | DuckDB | 55.35 | 218.4 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | start-two | 27.17 | 122.3 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | start-one | 31.07 | 142.5 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v47 | 13.64 | 62.4 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | DuckDB | 37.82 | 165.6 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | start-two | 14.35 | 62.2 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | start-one | 15.72 | 70.1 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | v47 | 236.58 | 1708.5 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | DuckDB | 399.23 | 3038.1 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | start-two | 253.11 | 1807.7 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | start-one | 243.34 | 1749.5 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | v47 | 301.70 | 2149.0 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | DuckDB | 435.51 | 3342.0 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | start-two | 285.91 | 2065.0 | 0.00 | 0 | 1/12 |
| Q13 phrase ranking | start-one | 271.69 | 1947.7 | 0.00 | 0 | 0/12 |
| large-27-exact | v47 | 891.16 | 6756.5 | 0.00 | 0 | 0/12 |
| large-27-exact | DuckDB | 342.77 | 2652.3 | 0.00 | 0 | 0/12 |
| large-27-exact | start-two | 813.79 | 6065.8 | 0.00 | 0 | 0/12 |
| large-27-exact | start-one | 848.63 | 6396.4 | 0.00 | 0 | 0/12 |
| large-17-group | v47 | 404.91 | 2959.4 | 0.00 | 0 | 0/12 |
| large-17-group | DuckDB | 261.29 | 2009.4 | 0.00 | 0 | 0/12 |
| large-17-group | start-two | 395.58 | 2803.0 | 0.00 | 0 | 0/12 |
| large-17-group | start-one | 386.19 | 2873.8 | 0.00 | 0 | 0/12 |
| large-8-exact | v47 | 135.76 | 899.3 | 0.00 | 0 | 0/12 |
| large-8-exact | DuckDB | 99.00 | 736.9 | 0.00 | 0 | 0/12 |
| large-8-exact | start-two | 139.09 | 940.5 | 0.00 | 0 | 0/12 |
| large-8-exact | start-one | 135.50 | 933.8 | 0.00 | 0 | 0/12 |
| large-4-exact | v47 | 54.65 | 344.4 | 0.00 | 0 | 0/12 |
| large-4-exact | DuckDB | 40.63 | 276.0 | 0.00 | 0 | 0/12 |
| large-4-exact | start-two | 53.40 | 348.9 | 0.00 | 0 | 0/12 |
| large-4-exact | start-one | 57.16 | 357.6 | 0.00 | 0 | 0/12 |
| short-collisions-exact | v47 | 2.65 | 15.6 | 0.00 | 0 | 0/12 |
| short-collisions-exact | DuckDB | 3.28 | 11.5 | 0.00 | 0 | 0/12 |
| short-collisions-exact | start-two | 2.65 | 15.4 | 0.00 | 0 | 0/12 |
| short-collisions-exact | start-one | 2.57 | 15.1 | 0.00 | 0 | 0/12 |
| self-spread-group | v47 | 12.92 | 88.8 | 0.00 | 0 | 0/12 |
| self-spread-group | DuckDB | 19.10 | 123.7 | 0.00 | 0 | 0/12 |
| self-spread-group | start-two | 12.56 | 85.9 | 0.00 | 0 | 0/12 |
| self-spread-group | start-one | 12.86 | 88.3 | 0.00 | 0 | 0/12 |
| self-many-group | v47 | 47.59 | 330.0 | 0.00 | 0 | 0/12 |
| self-many-group | DuckDB | 45.06 | 313.3 | 0.00 | 0 | 0/12 |
| self-many-group | start-two | 48.94 | 335.1 | 0.00 | 0 | 0/12 |
| self-many-group | start-one | 48.24 | 330.8 | 0.00 | 0 | 0/12 |
| self-hot-group | v47 | 15.32 | 101.7 | 0.00 | 0 | 0/12 |
| self-hot-group | DuckDB | 21.81 | 140.8 | 0.00 | 0 | 0/12 |
| self-hot-group | start-two | 14.35 | 99.6 | 0.00 | 0 | 0/12 |
| self-hot-group | start-one | 15.35 | 102.8 | 0.00 | 0 | 0/12 |
| self-many-exact | v47 | 36.79 | 250.6 | 0.00 | 0 | 0/12 |
| self-many-exact | DuckDB | 47.44 | 318.9 | 0.00 | 0 | 0/12 |
| self-many-exact | start-two | 38.79 | 269.1 | 0.00 | 0 | 0/12 |
| self-many-exact | start-one | 36.60 | 246.1 | 0.00 | 0 | 0/12 |
| short-be3-exact | v47 | 1.56 | 8.1 | 0.00 | 0 | 0/12 |
| short-be3-exact | DuckDB | 3.47 | 14.4 | 0.00 | 0 | 0/12 |
| short-be3-exact | start-two | 1.56 | 8.1 | 0.00 | 0 | 0/12 |
| short-be3-exact | start-one | 1.65 | 8.3 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | v47 | 111.59 | 647.6 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | DuckDB | 160.96 | 1122.2 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | start-two | 117.45 | 680.8 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | start-one | 116.60 | 697.9 | 0.00 | 0 | 0/12 |
| exact-URL-8 | v47 | 103.53 | 623.9 | 0.00 | 0 | 0/12 |
| exact-URL-8 | DuckDB | 151.49 | 1024.3 | 0.00 | 0 | 0/12 |
| exact-URL-8 | start-two | 112.18 | 655.1 | 0.00 | 0 | 0/12 |
| exact-URL-8 | start-one | 114.39 | 712.1 | 0.00 | 0 | 0/12 |
| exact-Title-8 | v47 | 115.81 | 724.9 | 0.00 | 0 | 0/12 |
| exact-Title-8 | DuckDB | 170.46 | 1134.3 | 0.00 | 0 | 0/12 |
| exact-Title-8 | start-two | 117.11 | 724.9 | 0.00 | 0 | 0/12 |
| exact-Title-8 | start-one | 121.92 | 762.2 | 0.00 | 0 | 0/12 |
| top8 | v47 | 32.52 | 159.8 | 0.00 | 0 | 0/12 |
| top8 | DuckDB | 39.63 | 248.8 | 0.00 | 0 | 0/12 |
| top8 | start-two | 35.39 | 170.6 | 0.00 | 0 | 0/12 |
| top8 | start-one | 35.89 | 183.9 | 0.00 | 0 | 0/12 |
| phrases8 | v47 | 28.55 | 151.5 | 0.00 | 0 | 0/12 |
| phrases8 | DuckDB | 35.85 | 223.4 | 0.00 | 0 | 0/12 |
| phrases8 | start-two | 30.70 | 160.9 | 0.00 | 0 | 0/12 |
| phrases8 | start-one | 32.07 | 178.7 | 0.00 | 0 | 0/12 |
| report-Q15-100 | v47 | 515.62 | 3858.0 | 0.00 | 0 | 0/12 |
| report-Q15-100 | DuckDB | 665.81 | 5144.1 | 0.00 | 0 | 0/12 |
| report-Q15-100 | start-two | 457.08 | 3302.0 | 0.00 | 0 | 0/12 |
| report-Q15-100 | start-one | 365.55 | 2679.9 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v47 | 390.01 | 2849.2 | 0.00 | 0 | 0/12 |
| report-Q14-100 | DuckDB | 870.80 | 6734.4 | 4.92 | 0 | 9/12 |
| report-Q14-100 | start-two | 360.32 | 2603.1 | 0.00 | 0 | 0/12 |
| report-Q14-100 | start-one | 369.57 | 2640.5 | 0.00 | 0 | 0/12 |

[starts48-b](starts48-b-stats.csv)
