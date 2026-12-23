### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 53.00 | 212.1 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | grow-near | 27.21 | 122.4 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | v46 | 25.82 | 117.3 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | DuckDB | 36.92 | 158.1 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | grow-near | 14.22 | 64.3 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | v46 | 13.67 | 62.9 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | DuckDB | 457.04 | 3533.4 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | grow-near | 286.36 | 2095.4 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | v46 | 343.49 | 2521.8 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | DuckDB | 388.47 | 2987.1 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | grow-near | 251.06 | 1815.6 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | v46 | 264.43 | 1948.2 | 0.00 | 0 | 1/6 |
| large-8-exact | DuckDB | 85.53 | 627.2 | 0.00 | 0 | 0/6 |
| large-8-exact | grow-near | 247.40 | 1791.9 | 0.00 | 0 | 0/6 |
| large-8-exact | v46 | 156.01 | 1106.0 | 0.00 | 0 | 0/6 |
| large-17-group | DuckDB | 213.92 | 1660.6 | 0.00 | 0 | 0/6 |
| large-17-group | grow-near | 381.79 | 2810.8 | 0.00 | 0 | 0/6 |
| large-17-group | v46 | 383.68 | 2837.6 | 0.00 | 0 | 0/6 |
| large-24-exact | DuckDB | 279.96 | 2181.6 | 0.00 | 0 | 0/6 |
| large-24-exact | grow-near | 659.66 | 4967.5 | 0.00 | 0 | 0/6 |
| large-24-exact | v46 | 724.33 | 5432.8 | 0.00 | 0 | 0/6 |
| report-Q14-100 | DuckDB | 874.49 | 6785.8 | 2.17 | 0 | 4/6 |
| report-Q14-100 | grow-near | 406.62 | 2965.0 | 0.00 | 0 | 2/6 |
| report-Q14-100 | v46 | 412.24 | 2970.8 | 0.00 | 0 | 1/6 |
| report-Q15-100 | DuckDB | 665.86 | 5124.1 | 0.00 | 0 | 0/6 |
| report-Q15-100 | grow-near | 422.59 | 3121.4 | 0.00 | 0 | 0/6 |
| report-Q15-100 | v46 | 446.65 | 3322.2 | 0.00 | 0 | 0/6 |
| phrases8 | DuckDB | 35.21 | 224.5 | 0.00 | 0 | 0/6 |
| phrases8 | grow-near | 28.74 | 152.5 | 0.00 | 0 | 0/6 |
| phrases8 | v46 | 29.20 | 158.3 | 0.00 | 0 | 0/6 |
| top8 | DuckDB | 38.94 | 249.1 | 0.00 | 0 | 0/6 |
| top8 | grow-near | 33.28 | 159.6 | 0.00 | 0 | 0/6 |
| top8 | v46 | 33.34 | 160.0 | 0.00 | 0 | 0/6 |
| report-Q14-8 | DuckDB | 75.36 | 509.5 | 0.00 | 0 | 0/6 |
| report-Q14-8 | grow-near | 48.14 | 241.5 | 0.00 | 0 | 0/6 |
| report-Q14-8 | v46 | 50.17 | 252.1 | 0.00 | 0 | 0/6 |
| report-Q15-8 | DuckDB | 61.90 | 412.9 | 0.00 | 0 | 0/6 |
| report-Q15-8 | grow-near | 52.93 | 272.5 | 0.00 | 0 | 0/6 |
| report-Q15-8 | v46 | 54.22 | 289.4 | 0.00 | 0 | 0/6 |
| self-spread-group | DuckDB | 18.33 | 119.5 | 0.00 | 0 | 0/6 |
| self-spread-group | grow-near | 12.49 | 87.1 | 0.00 | 0 | 0/6 |
| self-spread-group | v46 | 13.24 | 84.5 | 0.00 | 0 | 0/6 |
| self-many-group | DuckDB | 40.92 | 285.7 | 0.00 | 0 | 0/6 |
| self-many-group | grow-near | 44.72 | 310.5 | 0.00 | 0 | 0/6 |
| self-many-group | v46 | 46.36 | 318.5 | 0.00 | 0 | 0/6 |
| self-hot-group | DuckDB | 20.02 | 126.0 | 0.00 | 0 | 0/6 |
| self-hot-group | grow-near | 13.35 | 91.8 | 0.00 | 0 | 0/6 |
| self-hot-group | v46 | 13.34 | 92.8 | 0.00 | 0 | 0/6 |
| self-many-exact | DuckDB | 37.81 | 264.8 | 0.00 | 0 | 0/6 |
| self-many-exact | grow-near | 29.33 | 204.4 | 0.00 | 0 | 0/6 |
| self-many-exact | v46 | 29.76 | 196.1 | 0.00 | 0 | 1/6 |
| many-dense-SNAPPY-group | DuckDB | 43.02 | 302.2 | 0.00 | 0 | 0/6 |
| many-dense-SNAPPY-group | grow-near | 81.92 | 592.2 | 0.00 | 0 | 0/6 |
| many-dense-SNAPPY-group | v46 | 75.30 | 535.0 | 0.00 | 0 | 0/6 |
| exact-Title-8 | DuckDB | 168.63 | 1148.2 | 0.00 | 0 | 0/6 |
| exact-Title-8 | grow-near | 125.28 | 771.2 | 0.00 | 0 | 0/6 |
| exact-Title-8 | v46 | 126.49 | 757.1 | 0.00 | 0 | 0/6 |
| exact-URL-8 | DuckDB | 144.75 | 1010.9 | 0.00 | 0 | 0/6 |
| exact-URL-8 | grow-near | 129.35 | 794.0 | 0.00 | 0 | 0/6 |
| exact-URL-8 | v46 | 161.38 | 1055.7 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | DuckDB | 148.98 | 1011.8 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | grow-near | 120.03 | 740.5 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | v46 | 108.23 | 672.0 | 0.00 | 0 | 0/6 |
| short-be7-group | DuckDB | 4.71 | 20.4 | 0.00 | 0 | 0/6 |
| short-be7-group | grow-near | 3.43 | 17.6 | 0.00 | 0 | 0/6 |
| short-be7-group | v46 | 3.40 | 16.9 | 0.00 | 0 | 0/6 |
| short-collisions-exact | DuckDB | 3.19 | 11.8 | 0.00 | 0 | 0/6 |
| short-collisions-exact | grow-near | 2.61 | 15.6 | 0.00 | 0 | 0/6 |
| short-collisions-exact | v46 | 2.61 | 15.6 | 0.00 | 0 | 0/6 |
| large-1-exact | DuckDB | 9.99 | 63.4 | 0.00 | 0 | 0/6 |
| large-1-exact | grow-near | 14.48 | 90.3 | 0.00 | 0 | 0/6 |
| large-1-exact | v46 | 14.15 | 89.1 | 0.00 | 0 | 0/6 |
| large-2-exact | DuckDB | 28.64 | 183.2 | 0.00 | 0 | 0/6 |
| large-2-exact | grow-near | 44.17 | 272.7 | 0.00 | 0 | 0/6 |
| large-2-exact | v46 | 34.44 | 211.0 | 0.00 | 0 | 0/6 |
| large-4-exact | DuckDB | 37.51 | 263.8 | 0.00 | 0 | 0/6 |
| large-4-exact | grow-near | 48.94 | 335.2 | 0.00 | 0 | 0/6 |
| large-4-exact | v46 | 48.11 | 333.0 | 0.00 | 0 | 0/6 |
| large-12-exact | DuckDB | 157.86 | 1150.4 | 0.00 | 0 | 0/6 |
| large-12-exact | grow-near | 232.64 | 1663.2 | 0.00 | 0 | 0/6 |
| large-12-exact | v46 | 323.07 | 2357.4 | 0.00 | 0 | 0/6 |
| short-be3-group | DuckDB | 3.79 | 16.1 | 0.00 | 0 | 0/6 |
| short-be3-group | grow-near | 2.67 | 15.4 | 0.00 | 0 | 0/6 |
| short-be3-group | v46 | 2.74 | 15.1 | 0.00 | 0 | 0/6 |
| mix-high | DuckDB | 9.43 | 54.9 | 0.00 | 0 | 0/6 |
| mix-high | grow-near | 15.50 | 93.1 | 0.00 | 0 | 0/6 |
| mix-high | v46 | 15.09 | 91.1 | 0.00 | 0 | 0/6 |
| mix-long | DuckDB | 15.57 | 92.9 | 0.00 | 0 | 0/6 |
| mix-long | grow-near | 16.00 | 91.9 | 0.00 | 0 | 0/6 |
| mix-long | v46 | 15.70 | 90.8 | 0.00 | 0 | 0/6 |
| composite-wide | DuckDB | 17.28 | 116.8 | 0.00 | 0 | 0/6 |
| composite-wide | grow-near | 24.97 | 146.3 | 0.00 | 0 | 0/6 |
| composite-wide | v46 | 30.25 | 181.0 | 0.00 | 0 | 0/6 |

[grow47-a](grow47-a-stats.csv)
