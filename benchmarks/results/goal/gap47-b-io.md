### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | v46 | 32.14 | 150.9 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | DuckDB | 60.73 | 250.8 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | gap-fast | 31.21 | 154.4 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | gap-index | 30.70 | 144.2 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v46 | 13.13 | 60.2 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | DuckDB | 33.47 | 141.7 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | gap-fast | 13.00 | 59.8 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | gap-index | 13.39 | 60.3 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | v46 | 264.63 | 1900.9 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | DuckDB | 447.87 | 3420.6 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | gap-fast | 289.35 | 2118.5 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | gap-index | 292.43 | 2029.5 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | v46 | 283.57 | 2094.5 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | DuckDB | 507.14 | 3903.4 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | gap-fast | 283.46 | 2075.5 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | gap-index | 281.36 | 2046.1 | 0.00 | 0 | 0/12 |
| large-17-group | v46 | 537.04 | 3828.6 | 0.00 | 0 | 0/12 |
| large-17-group | DuckDB | 351.16 | 2683.0 | 0.00 | 0 | 0/12 |
| large-17-group | gap-fast | 548.43 | 4084.3 | 0.00 | 0 | 0/12 |
| large-17-group | gap-index | 513.95 | 3803.6 | 0.00 | 0 | 0/12 |
| large-8-exact | v46 | 175.45 | 1198.7 | 0.00 | 0 | 0/12 |
| large-8-exact | DuckDB | 101.25 | 740.2 | 0.00 | 0 | 0/12 |
| large-8-exact | gap-fast | 212.80 | 1472.5 | 0.00 | 0 | 0/12 |
| large-8-exact | gap-index | 203.88 | 1437.9 | 0.00 | 0 | 0/12 |
| short-collisions-exact | v46 | 3.58 | 16.6 | 0.00 | 0 | 0/12 |
| short-collisions-exact | DuckDB | 3.31 | 11.7 | 0.00 | 0 | 0/12 |
| short-collisions-exact | gap-fast | 3.60 | 16.5 | 0.00 | 0 | 0/12 |
| short-collisions-exact | gap-index | 3.52 | 16.8 | 0.00 | 0 | 0/12 |
| self-many-exact | v46 | 32.73 | 229.1 | 0.00 | 0 | 0/12 |
| self-many-exact | DuckDB | 42.04 | 286.0 | 0.00 | 0 | 0/12 |
| self-many-exact | gap-fast | 32.13 | 218.3 | 0.00 | 0 | 0/12 |
| self-many-exact | gap-index | 31.72 | 217.1 | 0.00 | 0 | 0/12 |
| self-spread-group | v46 | 13.86 | 92.8 | 0.00 | 0 | 0/12 |
| self-spread-group | DuckDB | 19.89 | 125.8 | 0.00 | 0 | 0/12 |
| self-spread-group | gap-fast | 13.38 | 91.5 | 0.00 | 0 | 0/12 |
| self-spread-group | gap-index | 13.60 | 91.3 | 0.00 | 0 | 0/12 |
| self-many-group | v46 | 51.03 | 346.7 | 0.00 | 0 | 0/12 |
| self-many-group | DuckDB | 44.86 | 306.5 | 0.00 | 0 | 0/12 |
| self-many-group | gap-fast | 50.76 | 344.5 | 0.00 | 0 | 0/12 |
| self-many-group | gap-index | 51.44 | 353.8 | 0.00 | 0 | 0/12 |
| self-hot-group | v46 | 14.23 | 98.6 | 0.00 | 0 | 0/12 |
| self-hot-group | DuckDB | 22.87 | 143.3 | 0.00 | 0 | 0/12 |
| self-hot-group | gap-fast | 14.98 | 98.9 | 0.00 | 0 | 0/12 |
| self-hot-group | gap-index | 15.24 | 97.7 | 0.00 | 0 | 0/12 |
| short-be7-group | v46 | 2.98 | 16.4 | 0.00 | 0 | 0/12 |
| short-be7-group | DuckDB | 4.46 | 17.6 | 0.00 | 0 | 0/12 |
| short-be7-group | gap-fast | 3.04 | 16.4 | 0.00 | 0 | 0/12 |
| short-be7-group | gap-index | 3.08 | 16.4 | 0.00 | 0 | 0/12 |
| short-be3-group | v46 | 3.13 | 16.8 | 0.00 | 0 | 0/12 |
| short-be3-group | DuckDB | 4.47 | 17.3 | 0.00 | 0 | 0/12 |
| short-be3-group | gap-fast | 3.18 | 16.8 | 0.00 | 0 | 0/12 |
| short-be3-group | gap-index | 3.19 | 16.8 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | v46 | 120.98 | 726.2 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | DuckDB | 165.67 | 1152.8 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | gap-fast | 123.73 | 762.9 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | gap-index | 121.82 | 733.5 | 0.00 | 0 | 0/12 |
| exact-Title-8 | v46 | 147.97 | 915.1 | 0.00 | 0 | 0/12 |
| exact-Title-8 | DuckDB | 225.43 | 1548.1 | 0.00 | 0 | 0/12 |
| exact-Title-8 | gap-fast | 171.14 | 1067.0 | 0.00 | 0 | 0/12 |
| exact-Title-8 | gap-index | 148.72 | 908.9 | 0.00 | 0 | 0/12 |
| exact-URL-8 | v46 | 120.88 | 739.3 | 0.00 | 0 | 0/12 |
| exact-URL-8 | DuckDB | 165.40 | 1135.3 | 0.00 | 0 | 0/12 |
| exact-URL-8 | gap-fast | 128.04 | 711.6 | 0.00 | 0 | 0/12 |
| exact-URL-8 | gap-index | 123.34 | 692.1 | 0.00 | 0 | 0/12 |
| top8 | v46 | 34.46 | 181.5 | 0.00 | 0 | 0/12 |
| top8 | DuckDB | 44.74 | 295.1 | 0.00 | 0 | 0/12 |
| top8 | gap-fast | 33.73 | 170.4 | 0.00 | 0 | 0/12 |
| top8 | gap-index | 34.91 | 181.9 | 0.00 | 0 | 0/12 |
| phrases8 | v46 | 29.59 | 159.9 | 0.00 | 0 | 0/12 |
| phrases8 | DuckDB | 43.29 | 278.4 | 0.00 | 0 | 0/12 |
| phrases8 | gap-fast | 30.49 | 164.4 | 0.00 | 0 | 0/12 |
| phrases8 | gap-index | 32.51 | 177.6 | 0.00 | 0 | 0/12 |
| report-Q15-100 | v46 | 478.78 | 3602.3 | 0.00 | 0 | 0/12 |
| report-Q15-100 | DuckDB | 790.96 | 6101.9 | 0.00 | 0 | 0/12 |
| report-Q15-100 | gap-fast | 588.83 | 4289.4 | 0.00 | 0 | 0/12 |
| report-Q15-100 | gap-index | 458.97 | 3405.2 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v46 | 541.39 | 3932.0 | 0.00 | 0 | 0/12 |
| report-Q14-100 | DuckDB | 1068.69 | 8215.7 | 5.15 | 0 | 9/12 |
| report-Q14-100 | gap-fast | 572.42 | 4232.2 | 0.00 | 0 | 0/12 |
| report-Q14-100 | gap-index | 525.20 | 3820.6 | 0.00 | 0 | 0/12 |

[gap47-b](gap47-b-stats.csv)
