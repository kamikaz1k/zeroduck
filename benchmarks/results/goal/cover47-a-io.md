### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 61.09 | 239.9 | 0.00 | 0 | 0/5 |
| Q37 URL ranking | cover-copy | 27.36 | 124.4 | 0.00 | 0 | 0/5 |
| Q37 URL ranking | cover-match | 29.27 | 135.0 | 0.00 | 0 | 0/5 |
| Q37 URL ranking | cover-both | 29.82 | 137.0 | 0.00 | 0 | 0/5 |
| Q37 URL ranking | v46 | 29.09 | 132.1 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | DuckDB | 33.62 | 133.4 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | cover-copy | 12.47 | 55.9 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | cover-match | 12.68 | 55.9 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | cover-both | 13.08 | 57.5 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | v46 | 12.69 | 57.5 | 0.00 | 0 | 0/5 |
| Q6 distinct phrases | DuckDB | 441.06 | 3250.9 | 0.00 | 0 | 0/5 |
| Q6 distinct phrases | cover-copy | 268.30 | 1949.4 | 0.00 | 0 | 0/5 |
| Q6 distinct phrases | cover-match | 281.40 | 2120.5 | 0.00 | 0 | 0/5 |
| Q6 distinct phrases | cover-both | 488.47 | 3663.4 | 0.00 | 0 | 0/5 |
| Q6 distinct phrases | v46 | 292.82 | 2136.9 | 0.00 | 0 | 0/5 |
| Q13 phrase ranking | DuckDB | 537.74 | 3988.5 | 0.00 | 0 | 0/5 |
| Q13 phrase ranking | cover-copy | 273.88 | 1993.4 | 0.00 | 0 | 0/5 |
| Q13 phrase ranking | cover-match | 267.30 | 1960.8 | 0.00 | 0 | 0/5 |
| Q13 phrase ranking | cover-both | 309.03 | 2331.5 | 0.00 | 0 | 0/5 |
| Q13 phrase ranking | v46 | 301.41 | 2196.6 | 0.00 | 0 | 0/5 |
| report-Q14-100 | DuckDB | 937.36 | 7228.1 | 62.61 | 0 | 4/5 |
| report-Q14-100 | cover-copy | 463.63 | 3387.5 | 0.00 | 0 | 0/5 |
| report-Q14-100 | cover-match | 431.49 | 3222.2 | 0.00 | 0 | 0/5 |
| report-Q14-100 | cover-both | 387.91 | 2879.1 | 0.00 | 0 | 0/5 |
| report-Q14-100 | v46 | 444.94 | 3243.5 | 0.00 | 0 | 0/5 |
| report-Q15-100 | DuckDB | 939.50 | 7280.4 | 0.00 | 0 | 0/5 |
| report-Q15-100 | cover-copy | 589.50 | 4230.9 | 0.00 | 0 | 0/5 |
| report-Q15-100 | cover-match | 487.53 | 3638.1 | 0.00 | 0 | 0/5 |
| report-Q15-100 | cover-both | 402.42 | 2964.1 | 0.00 | 0 | 0/5 |
| report-Q15-100 | v46 | 431.96 | 3227.0 | 0.00 | 0 | 0/5 |
| phrases8 | DuckDB | 49.43 | 313.4 | 0.00 | 0 | 0/5 |
| phrases8 | cover-copy | 29.70 | 152.9 | 0.00 | 0 | 0/5 |
| phrases8 | cover-match | 31.91 | 174.7 | 0.00 | 0 | 0/5 |
| phrases8 | cover-both | 30.30 | 166.9 | 0.00 | 0 | 0/5 |
| phrases8 | v46 | 31.59 | 169.1 | 0.00 | 0 | 0/5 |
| top8 | DuckDB | 44.44 | 270.6 | 0.00 | 0 | 0/5 |
| top8 | cover-copy | 32.62 | 159.9 | 0.00 | 0 | 0/5 |
| top8 | cover-match | 33.25 | 160.0 | 0.00 | 0 | 0/5 |
| top8 | cover-both | 34.67 | 184.0 | 0.00 | 0 | 0/5 |
| top8 | v46 | 36.89 | 177.2 | 0.00 | 0 | 0/5 |
| report-Q14-8 | DuckDB | 116.32 | 790.5 | 0.00 | 0 | 0/5 |
| report-Q14-8 | cover-copy | 57.75 | 296.6 | 0.00 | 0 | 0/5 |
| report-Q14-8 | cover-match | 56.87 | 332.5 | 0.00 | 0 | 0/5 |
| report-Q14-8 | cover-both | 74.17 | 416.3 | 0.00 | 0 | 0/5 |
| report-Q14-8 | v46 | 51.47 | 290.2 | 0.00 | 0 | 0/5 |
| report-Q15-8 | DuckDB | 62.40 | 418.5 | 0.00 | 0 | 0/5 |
| report-Q15-8 | cover-copy | 58.18 | 276.9 | 0.00 | 0 | 0/5 |
| report-Q15-8 | cover-match | 59.65 | 330.8 | 0.00 | 0 | 0/5 |
| report-Q15-8 | cover-both | 51.84 | 260.2 | 0.00 | 0 | 0/5 |
| report-Q15-8 | v46 | 52.97 | 303.1 | 0.00 | 0 | 0/5 |
| self-spread-group | DuckDB | 19.23 | 122.7 | 0.00 | 0 | 0/5 |
| self-spread-group | cover-copy | 12.56 | 86.9 | 0.00 | 0 | 0/5 |
| self-spread-group | cover-match | 12.41 | 80.7 | 0.00 | 0 | 0/5 |
| self-spread-group | cover-both | 13.62 | 86.6 | 0.00 | 0 | 0/5 |
| self-spread-group | v46 | 13.38 | 85.6 | 0.00 | 0 | 0/5 |
| self-many-group | DuckDB | 42.98 | 305.6 | 0.00 | 0 | 0/5 |
| self-many-group | cover-copy | 44.51 | 311.8 | 0.00 | 0 | 0/5 |
| self-many-group | cover-match | 47.25 | 325.5 | 0.00 | 0 | 0/5 |
| self-many-group | cover-both | 48.66 | 325.3 | 0.00 | 0 | 0/5 |
| self-many-group | v46 | 48.45 | 325.6 | 0.00 | 0 | 0/5 |
| self-hot-group | DuckDB | 40.55 | 249.6 | 0.00 | 0 | 0/5 |
| self-hot-group | cover-copy | 17.86 | 117.9 | 0.00 | 0 | 0/5 |
| self-hot-group | cover-match | 27.73 | 178.9 | 0.00 | 0 | 0/5 |
| self-hot-group | cover-both | 22.18 | 143.9 | 0.00 | 0 | 0/5 |
| self-hot-group | v46 | 20.96 | 142.3 | 0.00 | 0 | 0/5 |
| self-many-exact | DuckDB | 43.21 | 293.8 | 0.00 | 0 | 0/5 |
| self-many-exact | cover-copy | 44.11 | 314.3 | 0.00 | 0 | 0/5 |
| self-many-exact | cover-match | 32.81 | 232.0 | 0.00 | 0 | 0/5 |
| self-many-exact | cover-both | 35.97 | 260.3 | 0.00 | 0 | 0/5 |
| self-many-exact | v46 | 36.89 | 261.1 | 0.00 | 0 | 0/5 |
| many-dense-SNAPPY-group | DuckDB | 49.78 | 355.8 | 0.00 | 0 | 0/5 |
| many-dense-SNAPPY-group | cover-copy | 82.99 | 572.8 | 0.00 | 0 | 0/5 |
| many-dense-SNAPPY-group | cover-match | 71.61 | 518.5 | 0.00 | 0 | 0/5 |
| many-dense-SNAPPY-group | cover-both | 70.83 | 510.0 | 0.00 | 0 | 0/5 |
| many-dense-SNAPPY-group | v46 | 81.89 | 577.2 | 0.00 | 0 | 0/5 |
| exact-Title-8 | DuckDB | 194.19 | 1299.7 | 0.00 | 0 | 0/5 |
| exact-Title-8 | cover-copy | 126.73 | 743.8 | 0.00 | 0 | 0/5 |
| exact-Title-8 | cover-match | 121.58 | 775.4 | 0.00 | 0 | 0/5 |
| exact-Title-8 | cover-both | 127.93 | 777.3 | 0.00 | 0 | 0/5 |
| exact-Title-8 | v46 | 140.15 | 921.2 | 0.00 | 0 | 0/5 |
| exact-URL-8 | DuckDB | 200.08 | 1294.4 | 0.00 | 0 | 0/5 |
| exact-URL-8 | cover-copy | 120.87 | 835.5 | 0.00 | 0 | 0/5 |
| exact-URL-8 | cover-match | 110.83 | 699.9 | 0.00 | 0 | 0/5 |
| exact-URL-8 | cover-both | 120.13 | 707.1 | 0.00 | 0 | 0/5 |
| exact-URL-8 | v46 | 138.55 | 918.9 | 0.00 | 0 | 0/5 |
| exact-Referer-8 | DuckDB | 154.15 | 1043.9 | 0.00 | 0 | 0/5 |
| exact-Referer-8 | cover-copy | 114.52 | 685.4 | 0.00 | 0 | 0/5 |
| exact-Referer-8 | cover-match | 130.77 | 838.6 | 0.00 | 0 | 0/5 |
| exact-Referer-8 | cover-both | 115.20 | 700.0 | 0.00 | 0 | 0/5 |
| exact-Referer-8 | v46 | 107.98 | 675.1 | 0.00 | 0 | 0/5 |
| short-be3-group | DuckDB | 4.28 | 16.8 | 0.00 | 0 | 0/5 |
| short-be3-group | cover-copy | 2.56 | 14.9 | 0.00 | 0 | 0/5 |
| short-be3-group | cover-match | 2.83 | 15.4 | 0.00 | 0 | 0/5 |
| short-be3-group | cover-both | 2.57 | 15.0 | 0.00 | 0 | 0/5 |
| short-be3-group | v46 | 2.73 | 15.2 | 0.00 | 0 | 0/5 |
| short-be7-group | DuckDB | 4.24 | 16.0 | 0.00 | 0 | 0/5 |
| short-be7-group | cover-copy | 2.65 | 15.3 | 0.00 | 0 | 0/5 |
| short-be7-group | cover-match | 2.61 | 15.0 | 0.00 | 0 | 0/5 |
| short-be7-group | cover-both | 2.59 | 15.0 | 0.00 | 0 | 0/5 |
| short-be7-group | v46 | 2.60 | 15.0 | 0.00 | 0 | 0/5 |
| short-be16-group | DuckDB | 4.42 | 17.9 | 0.00 | 0 | 0/5 |
| short-be16-group | cover-copy | 5.60 | 33.2 | 0.00 | 0 | 0/5 |
| short-be16-group | cover-match | 5.79 | 33.6 | 0.00 | 0 | 0/5 |
| short-be16-group | cover-both | 5.74 | 35.7 | 0.00 | 0 | 0/5 |
| short-be16-group | v46 | 6.10 | 37.2 | 0.00 | 0 | 0/5 |
| short-variable-group | DuckDB | 6.86 | 29.4 | 0.00 | 0 | 0/5 |
| short-variable-group | cover-copy | 6.01 | 35.0 | 0.00 | 0 | 0/5 |
| short-variable-group | cover-match | 6.73 | 37.3 | 0.00 | 0 | 0/5 |
| short-variable-group | cover-both | 6.55 | 39.0 | 0.00 | 0 | 0/5 |
| short-variable-group | v46 | 6.79 | 39.4 | 0.00 | 0 | 0/5 |
| short-collisions-exact | DuckDB | 4.09 | 14.3 | 0.00 | 0 | 0/5 |
| short-collisions-exact | cover-copy | 2.54 | 15.8 | 0.00 | 0 | 0/5 |
| short-collisions-exact | cover-match | 2.68 | 16.9 | 0.00 | 0 | 0/5 |
| short-collisions-exact | cover-both | 3.51 | 18.1 | 0.00 | 0 | 0/5 |
| short-collisions-exact | v46 | 3.05 | 17.0 | 0.00 | 0 | 0/5 |
| mix-long | DuckDB | 24.26 | 147.8 | 0.00 | 0 | 0/5 |
| mix-long | cover-copy | 23.35 | 147.2 | 0.00 | 0 | 0/5 |
| mix-long | cover-match | 18.67 | 104.6 | 0.00 | 0 | 0/5 |
| mix-long | cover-both | 19.63 | 122.9 | 0.00 | 0 | 0/5 |
| mix-long | v46 | 17.37 | 104.2 | 0.00 | 0 | 0/5 |

[cover47-a](cover47-a-stats.csv)
