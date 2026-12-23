### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | v46 | 31.45 | 150.9 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | DuckDB | 60.96 | 251.6 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | gap-index | 30.05 | 137.2 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | gap-fast | 30.24 | 149.9 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | v46 | 13.24 | 60.7 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | DuckDB | 34.05 | 143.0 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | gap-index | 13.39 | 60.0 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | gap-fast | 13.07 | 59.8 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | v46 | 272.40 | 1976.8 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | DuckDB | 461.29 | 3528.0 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | gap-index | 293.09 | 2074.8 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | gap-fast | 291.74 | 2134.4 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | v46 | 296.30 | 2162.7 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | DuckDB | 485.95 | 3738.5 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | gap-index | 290.87 | 2061.5 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | gap-fast | 301.57 | 2188.9 | 0.00 | 0 | 0/24 |
| report-Q14-100 | v46 | 495.82 | 3591.1 | 0.00 | 0 | 1/24 |
| report-Q14-100 | DuckDB | 1068.69 | 8215.7 | 5.68 | 0 | 19/24 |
| report-Q14-100 | gap-index | 553.40 | 4040.2 | 0.00 | 0 | 1/24 |
| report-Q14-100 | gap-fast | 525.86 | 3850.8 | 0.00 | 0 | 2/24 |
| report-Q15-100 | v46 | 474.26 | 3527.4 | 0.00 | 0 | 0/24 |
| report-Q15-100 | DuckDB | 776.24 | 6000.2 | 0.00 | 0 | 0/24 |
| report-Q15-100 | gap-index | 469.13 | 3430.9 | 0.00 | 0 | 0/24 |
| report-Q15-100 | gap-fast | 484.80 | 3570.7 | 0.00 | 0 | 0/24 |
| phrases8 | v46 | 29.43 | 159.9 | 0.00 | 0 | 0/24 |
| phrases8 | DuckDB | 41.92 | 267.6 | 0.00 | 0 | 0/24 |
| phrases8 | gap-index | 31.00 | 165.4 | 0.00 | 0 | 0/24 |
| phrases8 | gap-fast | 30.21 | 162.7 | 0.00 | 0 | 0/24 |
| top8 | v46 | 35.21 | 175.9 | 0.00 | 0 | 0/24 |
| top8 | DuckDB | 45.76 | 299.0 | 0.00 | 0 | 0/24 |
| top8 | gap-index | 34.66 | 177.8 | 0.00 | 0 | 0/24 |
| top8 | gap-fast | 33.99 | 174.4 | 0.00 | 0 | 0/24 |
| exact-URL-8 | v46 | 123.56 | 752.5 | 0.00 | 0 | 0/24 |
| exact-URL-8 | DuckDB | 165.40 | 1135.3 | 0.00 | 0 | 0/24 |
| exact-URL-8 | gap-index | 124.31 | 740.4 | 0.00 | 0 | 0/24 |
| exact-URL-8 | gap-fast | 133.73 | 748.0 | 0.00 | 0 | 0/24 |
| exact-Title-8 | v46 | 138.58 | 855.4 | 0.00 | 0 | 0/24 |
| exact-Title-8 | DuckDB | 211.57 | 1470.9 | 0.00 | 0 | 0/24 |
| exact-Title-8 | gap-index | 148.72 | 908.9 | 0.00 | 0 | 0/24 |
| exact-Title-8 | gap-fast | 148.43 | 898.7 | 0.00 | 0 | 0/24 |
| exact-Referer-8 | v46 | 120.98 | 729.4 | 0.00 | 0 | 0/24 |
| exact-Referer-8 | DuckDB | 169.19 | 1189.0 | 0.00 | 0 | 0/24 |
| exact-Referer-8 | gap-index | 121.82 | 733.5 | 0.00 | 0 | 0/24 |
| exact-Referer-8 | gap-fast | 131.08 | 819.8 | 0.00 | 0 | 0/24 |
| short-be3-group | v46 | 3.62 | 18.0 | 0.00 | 0 | 0/24 |
| short-be3-group | DuckDB | 5.33 | 19.8 | 0.00 | 0 | 0/24 |
| short-be3-group | gap-index | 3.40 | 18.6 | 0.00 | 0 | 0/24 |
| short-be3-group | gap-fast | 3.88 | 20.0 | 0.00 | 0 | 0/24 |
| short-be7-group | v46 | 3.80 | 17.8 | 0.00 | 0 | 0/24 |
| short-be7-group | DuckDB | 5.95 | 20.6 | 0.00 | 0 | 0/24 |
| short-be7-group | gap-index | 3.36 | 17.2 | 0.00 | 0 | 0/24 |
| short-be7-group | gap-fast | 3.28 | 17.0 | 0.00 | 0 | 0/24 |
| self-hot-group | v46 | 14.32 | 99.5 | 0.00 | 0 | 0/24 |
| self-hot-group | DuckDB | 24.20 | 156.6 | 0.00 | 0 | 0/24 |
| self-hot-group | gap-index | 15.56 | 98.5 | 0.00 | 0 | 0/24 |
| self-hot-group | gap-fast | 14.92 | 98.9 | 0.00 | 0 | 0/24 |
| self-many-group | v46 | 51.03 | 346.7 | 0.00 | 0 | 0/24 |
| self-many-group | DuckDB | 47.00 | 325.2 | 0.00 | 0 | 0/24 |
| self-many-group | gap-index | 51.95 | 358.3 | 0.00 | 0 | 0/24 |
| self-many-group | gap-fast | 50.81 | 346.1 | 0.00 | 0 | 0/24 |
| self-spread-group | v46 | 14.45 | 102.3 | 0.00 | 0 | 0/24 |
| self-spread-group | DuckDB | 20.83 | 133.2 | 0.00 | 0 | 0/24 |
| self-spread-group | gap-index | 14.49 | 98.3 | 0.00 | 0 | 0/24 |
| self-spread-group | gap-fast | 13.73 | 95.6 | 0.00 | 0 | 0/24 |
| self-many-exact | v46 | 31.39 | 216.9 | 0.00 | 0 | 0/24 |
| self-many-exact | DuckDB | 43.27 | 300.4 | 0.00 | 0 | 0/24 |
| self-many-exact | gap-index | 32.05 | 220.2 | 0.00 | 0 | 0/24 |
| self-many-exact | gap-fast | 32.98 | 224.4 | 0.00 | 0 | 0/24 |
| short-collisions-exact | v46 | 3.58 | 16.6 | 0.00 | 0 | 0/24 |
| short-collisions-exact | DuckDB | 3.31 | 11.7 | 0.00 | 0 | 0/24 |
| short-collisions-exact | gap-index | 3.56 | 16.8 | 0.00 | 0 | 0/24 |
| short-collisions-exact | gap-fast | 3.60 | 16.4 | 0.00 | 0 | 0/24 |
| large-8-exact | v46 | 171.97 | 1172.3 | 0.00 | 0 | 0/24 |
| large-8-exact | DuckDB | 98.89 | 723.5 | 0.00 | 0 | 0/24 |
| large-8-exact | gap-index | 174.68 | 1177.3 | 0.00 | 0 | 0/24 |
| large-8-exact | gap-fast | 171.50 | 1196.8 | 0.00 | 0 | 0/24 |
| large-17-group | v46 | 519.95 | 3711.1 | 0.00 | 0 | 0/24 |
| large-17-group | DuckDB | 329.84 | 2534.0 | 0.00 | 0 | 0/24 |
| large-17-group | gap-index | 513.95 | 3803.6 | 0.00 | 0 | 0/24 |
| large-17-group | gap-fast | 479.26 | 3538.7 | 0.00 | 0 | 0/24 |

[gap47-a](gap47-a-stats.csv) · [gap47-b](gap47-b-stats.csv)
