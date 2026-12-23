### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | v46 | 30.82 | 149.0 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | DuckDB | 62.11 | 258.6 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | gap-index | 29.47 | 136.4 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | gap-fast | 30.04 | 144.7 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v46 | 13.45 | 61.1 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | DuckDB | 35.99 | 145.1 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | gap-index | 13.28 | 59.5 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | gap-fast | 13.17 | 59.8 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | v46 | 292.68 | 2123.2 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | DuckDB | 475.81 | 3613.3 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | gap-index | 294.69 | 2118.0 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | gap-fast | 293.85 | 2159.0 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | v46 | 299.07 | 2162.7 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | DuckDB | 459.28 | 3485.3 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | gap-index | 323.58 | 2297.2 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | gap-fast | 336.64 | 2364.7 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v46 | 481.50 | 3490.0 | 0.00 | 0 | 1/12 |
| report-Q14-100 | DuckDB | 1071.45 | 8287.1 | 7.44 | 0 | 10/12 |
| report-Q14-100 | gap-index | 570.91 | 4210.2 | 0.00 | 0 | 1/12 |
| report-Q14-100 | gap-fast | 503.05 | 3604.6 | 0.00 | 0 | 2/12 |
| report-Q15-100 | v46 | 472.90 | 3358.7 | 0.00 | 0 | 0/12 |
| report-Q15-100 | DuckDB | 754.04 | 5812.3 | 0.00 | 0 | 0/12 |
| report-Q15-100 | gap-index | 475.80 | 3456.3 | 0.00 | 0 | 0/12 |
| report-Q15-100 | gap-fast | 468.18 | 3418.2 | 0.00 | 0 | 0/12 |
| phrases8 | v46 | 29.33 | 160.3 | 0.00 | 0 | 0/12 |
| phrases8 | DuckDB | 38.48 | 250.0 | 0.00 | 0 | 0/12 |
| phrases8 | gap-index | 30.29 | 161.7 | 0.00 | 0 | 0/12 |
| phrases8 | gap-fast | 29.48 | 162.7 | 0.00 | 0 | 0/12 |
| top8 | v46 | 36.01 | 171.5 | 0.00 | 0 | 0/12 |
| top8 | DuckDB | 46.33 | 304.2 | 0.00 | 0 | 0/12 |
| top8 | gap-index | 33.25 | 171.7 | 0.00 | 0 | 0/12 |
| top8 | gap-fast | 34.44 | 178.0 | 0.00 | 0 | 0/12 |
| exact-URL-8 | v46 | 124.99 | 762.0 | 0.00 | 0 | 0/12 |
| exact-URL-8 | DuckDB | 164.82 | 1156.0 | 0.00 | 0 | 0/12 |
| exact-URL-8 | gap-index | 130.18 | 804.5 | 0.00 | 0 | 0/12 |
| exact-URL-8 | gap-fast | 142.71 | 902.9 | 0.00 | 0 | 0/12 |
| exact-Title-8 | v46 | 138.58 | 855.4 | 0.00 | 0 | 0/12 |
| exact-Title-8 | DuckDB | 202.83 | 1362.7 | 0.00 | 0 | 0/12 |
| exact-Title-8 | gap-index | 144.31 | 907.1 | 0.00 | 0 | 0/12 |
| exact-Title-8 | gap-fast | 146.00 | 872.6 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | v46 | 121.56 | 732.9 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | DuckDB | 175.45 | 1196.4 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | gap-index | 120.08 | 725.6 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | gap-fast | 142.21 | 882.9 | 0.00 | 0 | 0/12 |
| short-be3-group | v46 | 5.83 | 27.2 | 0.00 | 0 | 0/12 |
| short-be3-group | DuckDB | 11.91 | 48.7 | 0.00 | 0 | 0/12 |
| short-be3-group | gap-index | 7.12 | 33.6 | 0.00 | 0 | 0/12 |
| short-be3-group | gap-fast | 5.64 | 31.3 | 0.00 | 0 | 0/12 |
| short-be7-group | v46 | 4.97 | 23.3 | 0.00 | 0 | 0/12 |
| short-be7-group | DuckDB | 6.53 | 26.3 | 0.00 | 0 | 0/12 |
| short-be7-group | gap-index | 4.33 | 20.5 | 0.00 | 0 | 0/12 |
| short-be7-group | gap-fast | 4.48 | 23.6 | 0.00 | 0 | 0/12 |
| self-hot-group | v46 | 14.40 | 100.5 | 0.00 | 0 | 0/12 |
| self-hot-group | DuckDB | 27.55 | 177.1 | 0.00 | 0 | 0/12 |
| self-hot-group | gap-index | 15.76 | 105.3 | 0.00 | 0 | 0/12 |
| self-hot-group | gap-fast | 14.92 | 98.9 | 0.00 | 0 | 0/12 |
| self-many-group | v46 | 50.10 | 350.3 | 0.00 | 0 | 0/12 |
| self-many-group | DuckDB | 50.65 | 358.1 | 0.00 | 0 | 0/12 |
| self-many-group | gap-index | 52.16 | 364.2 | 0.00 | 0 | 0/12 |
| self-many-group | gap-fast | 51.15 | 352.7 | 0.00 | 0 | 0/12 |
| self-spread-group | v46 | 17.29 | 111.8 | 0.00 | 0 | 0/12 |
| self-spread-group | DuckDB | 25.31 | 168.6 | 0.00 | 0 | 0/12 |
| self-spread-group | gap-index | 16.83 | 115.8 | 0.00 | 0 | 0/12 |
| self-spread-group | gap-fast | 15.91 | 109.8 | 0.00 | 0 | 0/12 |
| self-many-exact | v46 | 31.39 | 213.1 | 0.00 | 0 | 0/12 |
| self-many-exact | DuckDB | 43.78 | 307.0 | 0.00 | 0 | 0/12 |
| self-many-exact | gap-index | 32.17 | 222.0 | 0.00 | 0 | 0/12 |
| self-many-exact | gap-fast | 33.12 | 224.4 | 0.00 | 0 | 0/12 |
| short-collisions-exact | v46 | 3.18 | 16.3 | 0.00 | 0 | 0/12 |
| short-collisions-exact | DuckDB | 3.37 | 12.0 | 0.00 | 0 | 0/12 |
| short-collisions-exact | gap-index | 3.70 | 17.4 | 0.00 | 0 | 0/12 |
| short-collisions-exact | gap-fast | 3.22 | 16.0 | 0.00 | 0 | 0/12 |
| large-8-exact | v46 | 146.90 | 995.2 | 0.00 | 0 | 0/12 |
| large-8-exact | DuckDB | 91.58 | 668.0 | 0.00 | 0 | 0/12 |
| large-8-exact | gap-index | 153.86 | 1056.1 | 0.00 | 0 | 0/12 |
| large-8-exact | gap-fast | 150.08 | 1029.0 | 0.00 | 0 | 0/12 |
| large-17-group | v46 | 504.56 | 3684.9 | 0.00 | 0 | 0/12 |
| large-17-group | DuckDB | 303.36 | 2333.8 | 0.00 | 0 | 0/12 |
| large-17-group | gap-index | 524.63 | 3918.2 | 0.00 | 0 | 0/12 |
| large-17-group | gap-fast | 420.76 | 3105.0 | 0.00 | 0 | 0/12 |

[gap47-a](gap47-a-stats.csv)
