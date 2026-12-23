### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 69.31 | 297.1 | 0.00 | 0 | 0/5 |
| Q37 URL ranking | cover-both | 41.68 | 213.3 | 0.00 | 0 | 0/5 |
| Q37 URL ranking | cover-match | 38.11 | 180.3 | 0.00 | 0 | 0/5 |
| Q37 URL ranking | cover-copy | 33.47 | 168.7 | 0.00 | 0 | 0/5 |
| Q37 URL ranking | v46 | 40.12 | 196.9 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | DuckDB | 35.00 | 143.2 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | cover-both | 12.63 | 55.7 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | cover-match | 13.24 | 57.9 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | cover-copy | 12.99 | 56.6 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | v46 | 12.76 | 56.8 | 0.00 | 0 | 0/5 |
| Q6 distinct phrases | DuckDB | 386.25 | 2925.2 | 0.00 | 0 | 0/5 |
| Q6 distinct phrases | cover-both | 245.56 | 1723.9 | 0.00 | 0 | 0/5 |
| Q6 distinct phrases | cover-match | 288.58 | 2119.3 | 0.00 | 0 | 0/5 |
| Q6 distinct phrases | cover-copy | 328.17 | 2434.0 | 0.00 | 0 | 0/5 |
| Q6 distinct phrases | v46 | 253.90 | 1867.4 | 0.00 | 0 | 0/5 |
| Q13 phrase ranking | DuckDB | 462.28 | 3517.4 | 0.00 | 0 | 0/5 |
| Q13 phrase ranking | cover-both | 294.57 | 2076.7 | 0.00 | 0 | 1/5 |
| Q13 phrase ranking | cover-match | 251.12 | 1851.3 | 0.00 | 0 | 0/5 |
| Q13 phrase ranking | cover-copy | 278.29 | 1963.3 | 0.00 | 0 | 1/5 |
| Q13 phrase ranking | v46 | 296.12 | 2132.4 | 0.00 | 0 | 1/5 |
| mix-long | DuckDB | 17.20 | 98.1 | 0.00 | 0 | 0/5 |
| mix-long | cover-both | 15.79 | 90.5 | 0.00 | 0 | 0/5 |
| mix-long | cover-match | 16.71 | 92.0 | 0.00 | 0 | 0/5 |
| mix-long | cover-copy | 15.88 | 93.4 | 0.00 | 0 | 0/5 |
| mix-long | v46 | 15.75 | 89.1 | 0.00 | 0 | 0/5 |
| short-collisions-exact | DuckDB | 2.92 | 10.8 | 0.00 | 0 | 0/5 |
| short-collisions-exact | cover-both | 2.66 | 16.9 | 0.00 | 0 | 0/5 |
| short-collisions-exact | cover-match | 2.67 | 16.7 | 0.00 | 0 | 0/5 |
| short-collisions-exact | cover-copy | 2.98 | 16.3 | 0.00 | 0 | 0/5 |
| short-collisions-exact | v46 | 2.71 | 15.4 | 0.00 | 0 | 0/5 |
| short-variable-group | DuckDB | 4.96 | 21.0 | 0.00 | 0 | 0/5 |
| short-variable-group | cover-both | 5.36 | 27.7 | 0.00 | 0 | 0/5 |
| short-variable-group | cover-match | 5.03 | 30.2 | 0.00 | 0 | 0/5 |
| short-variable-group | cover-copy | 4.89 | 28.3 | 0.00 | 0 | 0/5 |
| short-variable-group | v46 | 4.69 | 29.0 | 0.00 | 0 | 0/5 |
| short-be16-group | DuckDB | 5.36 | 20.3 | 0.00 | 0 | 0/5 |
| short-be16-group | cover-both | 6.70 | 39.5 | 0.00 | 0 | 0/5 |
| short-be16-group | cover-match | 7.18 | 41.7 | 0.00 | 0 | 0/5 |
| short-be16-group | cover-copy | 6.55 | 35.8 | 0.00 | 0 | 0/5 |
| short-be16-group | v46 | 7.01 | 38.4 | 0.00 | 0 | 0/5 |
| short-be7-group | DuckDB | 4.33 | 16.9 | 0.00 | 0 | 0/5 |
| short-be7-group | cover-both | 2.75 | 15.3 | 0.00 | 0 | 0/5 |
| short-be7-group | cover-match | 2.95 | 15.9 | 0.00 | 0 | 0/5 |
| short-be7-group | cover-copy | 2.86 | 14.9 | 0.00 | 0 | 0/5 |
| short-be7-group | v46 | 2.60 | 15.1 | 0.00 | 0 | 0/5 |
| short-be3-group | DuckDB | 6.05 | 23.5 | 0.00 | 0 | 0/5 |
| short-be3-group | cover-both | 3.57 | 18.8 | 0.00 | 0 | 0/5 |
| short-be3-group | cover-match | 3.48 | 16.6 | 0.00 | 0 | 0/5 |
| short-be3-group | cover-copy | 3.42 | 17.1 | 0.00 | 0 | 0/5 |
| short-be3-group | v46 | 3.60 | 16.5 | 0.00 | 0 | 0/5 |
| exact-Referer-8 | DuckDB | 161.51 | 1148.5 | 0.00 | 0 | 0/5 |
| exact-Referer-8 | cover-both | 109.78 | 660.2 | 0.00 | 0 | 0/5 |
| exact-Referer-8 | cover-match | 129.47 | 757.2 | 0.00 | 0 | 1/5 |
| exact-Referer-8 | cover-copy | 108.25 | 648.7 | 0.00 | 0 | 0/5 |
| exact-Referer-8 | v46 | 144.86 | 902.4 | 0.00 | 0 | 0/5 |
| exact-URL-8 | DuckDB | 181.62 | 1245.3 | 0.00 | 0 | 0/5 |
| exact-URL-8 | cover-both | 113.85 | 662.6 | 0.00 | 0 | 0/5 |
| exact-URL-8 | cover-match | 132.40 | 801.2 | 0.00 | 0 | 0/5 |
| exact-URL-8 | cover-copy | 105.13 | 653.2 | 0.00 | 0 | 0/5 |
| exact-URL-8 | v46 | 120.96 | 714.5 | 0.00 | 0 | 0/5 |
| exact-Title-8 | DuckDB | 229.27 | 1608.9 | 0.00 | 0 | 0/5 |
| exact-Title-8 | cover-both | 155.21 | 885.0 | 0.00 | 0 | 0/5 |
| exact-Title-8 | cover-match | 121.68 | 827.0 | 0.00 | 0 | 0/5 |
| exact-Title-8 | cover-copy | 168.75 | 1059.3 | 0.00 | 0 | 0/5 |
| exact-Title-8 | v46 | 129.54 | 802.1 | 0.00 | 0 | 0/5 |
| many-dense-SNAPPY-group | DuckDB | 60.86 | 406.9 | 0.00 | 0 | 0/5 |
| many-dense-SNAPPY-group | cover-both | 76.63 | 551.4 | 0.00 | 0 | 0/5 |
| many-dense-SNAPPY-group | cover-match | 76.77 | 545.6 | 0.00 | 0 | 0/5 |
| many-dense-SNAPPY-group | cover-copy | 76.71 | 542.2 | 0.00 | 0 | 0/5 |
| many-dense-SNAPPY-group | v46 | 88.92 | 624.4 | 0.00 | 0 | 0/5 |
| self-many-exact | DuckDB | 36.51 | 246.8 | 0.00 | 0 | 0/5 |
| self-many-exact | cover-both | 28.93 | 191.6 | 0.00 | 0 | 0/5 |
| self-many-exact | cover-match | 27.70 | 194.9 | 0.00 | 0 | 0/5 |
| self-many-exact | cover-copy | 27.32 | 192.0 | 0.00 | 0 | 0/5 |
| self-many-exact | v46 | 27.43 | 192.6 | 0.00 | 0 | 0/5 |
| self-hot-group | DuckDB | 19.56 | 121.9 | 0.00 | 0 | 0/5 |
| self-hot-group | cover-both | 13.30 | 92.2 | 0.00 | 0 | 0/5 |
| self-hot-group | cover-match | 13.23 | 93.0 | 0.00 | 0 | 0/5 |
| self-hot-group | cover-copy | 13.40 | 94.5 | 0.00 | 0 | 0/5 |
| self-hot-group | v46 | 13.04 | 92.2 | 0.00 | 0 | 0/5 |
| self-many-group | DuckDB | 41.15 | 282.4 | 0.00 | 0 | 0/5 |
| self-many-group | cover-both | 45.33 | 317.8 | 0.00 | 0 | 0/5 |
| self-many-group | cover-match | 45.87 | 322.7 | 0.00 | 0 | 0/5 |
| self-many-group | cover-copy | 45.59 | 315.9 | 0.00 | 0 | 0/5 |
| self-many-group | v46 | 47.37 | 319.9 | 0.00 | 0 | 0/5 |
| self-spread-group | DuckDB | 22.02 | 133.1 | 0.00 | 0 | 0/5 |
| self-spread-group | cover-both | 16.32 | 104.8 | 0.00 | 0 | 0/5 |
| self-spread-group | cover-match | 17.38 | 114.8 | 0.00 | 0 | 0/5 |
| self-spread-group | cover-copy | 14.38 | 99.1 | 0.00 | 0 | 0/5 |
| self-spread-group | v46 | 15.87 | 101.2 | 0.00 | 0 | 0/5 |
| report-Q15-8 | DuckDB | 66.27 | 452.5 | 0.00 | 0 | 0/5 |
| report-Q15-8 | cover-both | 55.62 | 294.7 | 0.00 | 0 | 0/5 |
| report-Q15-8 | cover-match | 55.48 | 279.7 | 0.00 | 0 | 0/5 |
| report-Q15-8 | cover-copy | 51.78 | 265.3 | 0.00 | 0 | 0/5 |
| report-Q15-8 | v46 | 54.08 | 270.4 | 0.00 | 0 | 0/5 |
| report-Q14-8 | DuckDB | 71.29 | 488.9 | 0.00 | 0 | 0/5 |
| report-Q14-8 | cover-both | 47.65 | 241.3 | 0.00 | 0 | 0/5 |
| report-Q14-8 | cover-match | 48.48 | 247.7 | 0.00 | 0 | 0/5 |
| report-Q14-8 | cover-copy | 47.75 | 246.7 | 0.00 | 0 | 0/5 |
| report-Q14-8 | v46 | 48.70 | 245.6 | 0.00 | 0 | 0/5 |
| top8 | DuckDB | 44.90 | 288.1 | 0.00 | 0 | 0/5 |
| top8 | cover-both | 37.98 | 197.8 | 0.00 | 0 | 0/5 |
| top8 | cover-match | 36.84 | 211.0 | 0.00 | 0 | 0/5 |
| top8 | cover-copy | 42.80 | 240.1 | 0.00 | 0 | 0/5 |
| top8 | v46 | 34.74 | 196.8 | 0.00 | 0 | 0/5 |
| phrases8 | DuckDB | 52.10 | 321.4 | 0.00 | 0 | 0/5 |
| phrases8 | cover-both | 36.80 | 187.9 | 0.00 | 0 | 0/5 |
| phrases8 | cover-match | 32.52 | 186.7 | 0.00 | 0 | 0/5 |
| phrases8 | cover-copy | 31.38 | 176.2 | 0.00 | 0 | 0/5 |
| phrases8 | v46 | 36.53 | 188.6 | 0.00 | 0 | 0/5 |
| report-Q15-100 | DuckDB | 822.89 | 6424.0 | 0.00 | 0 | 0/5 |
| report-Q15-100 | cover-both | 462.68 | 3391.4 | 0.00 | 0 | 1/5 |
| report-Q15-100 | cover-match | 418.72 | 3088.6 | 0.00 | 0 | 1/5 |
| report-Q15-100 | cover-copy | 404.22 | 3027.5 | 0.00 | 0 | 1/5 |
| report-Q15-100 | v46 | 457.75 | 3436.6 | 0.00 | 0 | 0/5 |
| report-Q14-100 | DuckDB | 1019.64 | 7746.2 | 0.23 | 0 | 3/5 |
| report-Q14-100 | cover-both | 435.53 | 3202.9 | 0.00 | 0 | 2/5 |
| report-Q14-100 | cover-match | 414.51 | 3011.3 | 0.00 | 0 | 0/5 |
| report-Q14-100 | cover-copy | 460.59 | 3385.3 | 0.00 | 0 | 1/5 |
| report-Q14-100 | v46 | 450.01 | 3314.7 | 0.00 | 0 | 1/5 |

[cover47-b](cover47-b-stats.csv)
