### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 54.42 | 216.1 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | grow-near | 26.41 | 124.0 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | v46 | 28.03 | 130.3 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | DuckDB | 35.85 | 152.3 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | grow-near | 13.74 | 64.5 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | v46 | 14.01 | 64.6 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | DuckDB | 379.66 | 2916.5 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | grow-near | 251.71 | 1779.4 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | v46 | 258.10 | 1833.9 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | DuckDB | 587.11 | 4454.1 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | grow-near | 411.00 | 3055.0 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | v46 | 384.75 | 2783.9 | 0.00 | 0 | 0/6 |
| composite-wide | DuckDB | 20.73 | 129.2 | 0.00 | 0 | 0/6 |
| composite-wide | grow-near | 28.26 | 165.1 | 0.00 | 0 | 0/6 |
| composite-wide | v46 | 29.02 | 173.9 | 0.00 | 0 | 0/6 |
| mix-long | DuckDB | 16.11 | 91.2 | 0.00 | 0 | 0/6 |
| mix-long | grow-near | 15.96 | 94.7 | 0.00 | 0 | 0/6 |
| mix-long | v46 | 15.92 | 94.0 | 0.00 | 0 | 0/6 |
| mix-high | DuckDB | 11.99 | 69.8 | 0.00 | 0 | 0/6 |
| mix-high | grow-near | 15.81 | 93.7 | 0.00 | 0 | 0/6 |
| mix-high | v46 | 17.69 | 106.4 | 0.00 | 0 | 0/6 |
| short-be3-group | DuckDB | 4.06 | 16.0 | 0.00 | 0 | 0/6 |
| short-be3-group | grow-near | 2.59 | 15.0 | 0.00 | 0 | 0/6 |
| short-be3-group | v46 | 2.83 | 15.4 | 0.00 | 0 | 0/6 |
| large-12-exact | DuckDB | 113.47 | 854.5 | 0.00 | 0 | 0/6 |
| large-12-exact | grow-near | 226.61 | 1620.1 | 0.00 | 0 | 0/6 |
| large-12-exact | v46 | 224.16 | 1566.5 | 0.00 | 0 | 0/6 |
| large-4-exact | DuckDB | 39.24 | 267.4 | 0.00 | 0 | 0/6 |
| large-4-exact | grow-near | 48.59 | 333.8 | 0.00 | 0 | 0/6 |
| large-4-exact | v46 | 50.71 | 338.7 | 0.00 | 0 | 0/6 |
| large-2-exact | DuckDB | 25.16 | 158.5 | 0.00 | 0 | 0/6 |
| large-2-exact | grow-near | 30.70 | 187.0 | 0.00 | 0 | 0/6 |
| large-2-exact | v46 | 32.55 | 196.5 | 0.00 | 0 | 0/6 |
| large-1-exact | DuckDB | 11.19 | 64.1 | 0.00 | 0 | 0/6 |
| large-1-exact | grow-near | 14.03 | 90.3 | 0.00 | 0 | 0/6 |
| large-1-exact | v46 | 13.92 | 89.7 | 0.00 | 0 | 0/6 |
| short-collisions-exact | DuckDB | 3.16 | 11.7 | 0.00 | 0 | 0/6 |
| short-collisions-exact | grow-near | 2.65 | 15.5 | 0.00 | 0 | 0/6 |
| short-collisions-exact | v46 | 2.63 | 15.7 | 0.00 | 0 | 0/6 |
| short-be7-group | DuckDB | 4.63 | 18.5 | 0.00 | 0 | 0/6 |
| short-be7-group | grow-near | 2.62 | 15.6 | 0.00 | 0 | 0/6 |
| short-be7-group | v46 | 2.61 | 15.5 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | DuckDB | 147.50 | 1004.4 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | grow-near | 111.96 | 673.2 | 0.00 | 0 | 1/6 |
| exact-Referer-8 | v46 | 109.95 | 668.3 | 0.00 | 0 | 0/6 |
| exact-URL-8 | DuckDB | 147.82 | 1043.3 | 0.00 | 0 | 0/6 |
| exact-URL-8 | grow-near | 119.00 | 788.7 | 0.00 | 0 | 0/6 |
| exact-URL-8 | v46 | 102.85 | 625.0 | 0.00 | 0 | 0/6 |
| exact-Title-8 | DuckDB | 213.44 | 1430.9 | 0.00 | 0 | 0/6 |
| exact-Title-8 | grow-near | 130.55 | 786.7 | 0.00 | 0 | 0/6 |
| exact-Title-8 | v46 | 134.47 | 791.1 | 0.00 | 0 | 0/6 |
| many-dense-SNAPPY-group | DuckDB | 42.22 | 284.8 | 0.00 | 0 | 0/6 |
| many-dense-SNAPPY-group | grow-near | 76.08 | 530.2 | 0.00 | 0 | 0/6 |
| many-dense-SNAPPY-group | v46 | 70.90 | 518.3 | 0.00 | 0 | 0/6 |
| self-many-exact | DuckDB | 35.77 | 244.9 | 0.00 | 0 | 0/6 |
| self-many-exact | grow-near | 27.84 | 195.7 | 0.00 | 0 | 0/6 |
| self-many-exact | v46 | 28.40 | 198.4 | 0.00 | 0 | 0/6 |
| self-hot-group | DuckDB | 25.09 | 159.0 | 0.00 | 0 | 0/6 |
| self-hot-group | grow-near | 15.55 | 106.5 | 0.00 | 0 | 0/6 |
| self-hot-group | v46 | 13.38 | 92.9 | 0.00 | 0 | 0/6 |
| self-many-group | DuckDB | 55.62 | 380.6 | 0.00 | 0 | 0/6 |
| self-many-group | grow-near | 55.24 | 389.9 | 0.00 | 0 | 0/6 |
| self-many-group | v46 | 54.35 | 372.0 | 0.00 | 0 | 0/6 |
| self-spread-group | DuckDB | 18.64 | 117.4 | 0.00 | 0 | 0/6 |
| self-spread-group | grow-near | 11.78 | 79.8 | 0.00 | 0 | 0/6 |
| self-spread-group | v46 | 12.04 | 81.7 | 0.00 | 0 | 0/6 |
| report-Q15-8 | DuckDB | 60.47 | 383.2 | 0.00 | 0 | 0/6 |
| report-Q15-8 | grow-near | 52.30 | 283.3 | 0.00 | 0 | 0/6 |
| report-Q15-8 | v46 | 51.83 | 287.7 | 0.00 | 0 | 0/6 |
| report-Q14-8 | DuckDB | 71.57 | 485.2 | 0.00 | 0 | 0/6 |
| report-Q14-8 | grow-near | 47.25 | 240.3 | 0.00 | 0 | 0/6 |
| report-Q14-8 | v46 | 47.23 | 238.6 | 0.00 | 0 | 0/6 |
| top8 | DuckDB | 38.67 | 247.2 | 0.00 | 0 | 0/6 |
| top8 | grow-near | 31.64 | 152.7 | 0.00 | 0 | 0/6 |
| top8 | v46 | 32.14 | 154.9 | 0.00 | 0 | 0/6 |
| phrases8 | DuckDB | 36.19 | 229.2 | 0.00 | 0 | 0/6 |
| phrases8 | grow-near | 28.00 | 147.7 | 0.00 | 0 | 0/6 |
| phrases8 | v46 | 28.28 | 148.6 | 0.00 | 0 | 0/6 |
| report-Q15-100 | DuckDB | 583.08 | 4463.2 | 0.00 | 0 | 0/6 |
| report-Q15-100 | grow-near | 407.27 | 2988.4 | 0.00 | 0 | 2/6 |
| report-Q15-100 | v46 | 450.52 | 3347.6 | 0.00 | 0 | 0/6 |
| report-Q14-100 | DuckDB | 1100.23 | 8456.3 | 78.10 | 0 | 6/6 |
| report-Q14-100 | grow-near | 490.23 | 3588.2 | 0.00 | 0 | 0/6 |
| report-Q14-100 | v46 | 424.06 | 3147.6 | 0.00 | 0 | 0/6 |
| large-24-exact | DuckDB | 263.51 | 2026.1 | 0.00 | 0 | 0/6 |
| large-24-exact | grow-near | 744.05 | 5542.8 | 0.00 | 0 | 0/6 |
| large-24-exact | v46 | 630.88 | 4737.3 | 0.00 | 0 | 0/6 |
| large-17-group | DuckDB | 194.00 | 1480.3 | 0.00 | 0 | 0/6 |
| large-17-group | grow-near | 364.79 | 2640.9 | 0.00 | 0 | 0/6 |
| large-17-group | v46 | 361.47 | 2614.5 | 0.00 | 0 | 0/6 |
| large-8-exact | DuckDB | 77.03 | 576.1 | 0.00 | 0 | 0/6 |
| large-8-exact | grow-near | 132.59 | 882.6 | 0.00 | 0 | 0/6 |
| large-8-exact | v46 | 133.46 | 912.3 | 0.00 | 0 | 0/6 |

[grow47-b](grow47-b-stats.csv)
