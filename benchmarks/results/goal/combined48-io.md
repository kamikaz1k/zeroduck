### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 55.37 | 215.4 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | stream-direct | 26.12 | 118.8 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | direct-index | 26.21 | 118.7 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | direct-index-next | 26.36 | 119.4 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | v47 | 26.21 | 118.9 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | DuckDB | 36.12 | 156.0 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | stream-direct | 13.53 | 60.2 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | direct-index | 14.22 | 64.6 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | direct-index-next | 13.75 | 60.6 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | v47 | 13.77 | 60.0 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | DuckDB | 435.68 | 3327.9 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | stream-direct | 265.50 | 1925.5 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | direct-index | 263.21 | 1913.3 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | direct-index-next | 249.02 | 1819.2 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | v47 | 263.14 | 1918.7 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | DuckDB | 452.90 | 3491.9 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | stream-direct | 281.12 | 2022.1 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | direct-index | 283.83 | 2040.3 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | direct-index-next | 250.86 | 1816.6 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | v47 | 271.36 | 1963.4 | 0.00 | 0 | 0/40 |
| report-Q9-100 | DuckDB | 436.55 | 3368.6 | 0.00 | 0 | 0/40 |
| report-Q9-100 | stream-direct | 227.16 | 1463.2 | 0.00 | 0 | 1/40 |
| report-Q9-100 | direct-index | 200.52 | 1317.5 | 0.00 | 0 | 3/40 |
| report-Q9-100 | direct-index-next | 207.91 | 1405.0 | 0.00 | 0 | 1/40 |
| report-Q9-100 | v47 | 227.89 | 1534.9 | 0.00 | 0 | 0/40 |
| report-Q11-100 | DuckDB | 126.21 | 940.9 | 0.00 | 0 | 1/40 |
| report-Q11-100 | stream-direct | 51.80 | 362.8 | 0.00 | 0 | 0/40 |
| report-Q11-100 | direct-index | 52.06 | 364.5 | 0.00 | 0 | 0/40 |
| report-Q11-100 | direct-index-next | 52.70 | 370.3 | 0.00 | 0 | 0/40 |
| report-Q11-100 | v47 | 52.73 | 376.4 | 0.00 | 0 | 0/40 |
| report-Q14-100 | DuckDB | 965.37 | 7456.4 | 3.34 | 0 | 28/40 |
| report-Q14-100 | stream-direct | 399.35 | 2878.2 | 0.00 | 0 | 4/40 |
| report-Q14-100 | direct-index | 386.38 | 2796.2 | 0.00 | 0 | 0/40 |
| report-Q14-100 | direct-index-next | 365.32 | 2621.4 | 0.00 | 0 | 3/40 |
| report-Q14-100 | v47 | 414.17 | 2977.1 | 0.00 | 0 | 2/40 |
| report-Q15-100 | DuckDB | 621.50 | 4745.9 | 0.00 | 0 | 0/40 |
| report-Q15-100 | stream-direct | 380.80 | 2777.9 | 0.00 | 0 | 0/40 |
| report-Q15-100 | direct-index | 354.57 | 2566.7 | 0.00 | 0 | 0/40 |
| report-Q15-100 | direct-index-next | 346.48 | 2486.3 | 0.00 | 0 | 0/40 |
| report-Q15-100 | v47 | 375.26 | 2728.0 | 0.00 | 0 | 0/40 |
| report-Q9-8 | DuckDB | 34.28 | 205.5 | 0.00 | 0 | 0/40 |
| report-Q9-8 | stream-direct | 26.63 | 131.7 | 0.00 | 0 | 0/40 |
| report-Q9-8 | direct-index | 25.57 | 129.2 | 0.00 | 0 | 0/40 |
| report-Q9-8 | direct-index-next | 25.86 | 129.0 | 0.00 | 0 | 0/40 |
| report-Q9-8 | v47 | 26.95 | 133.5 | 0.00 | 0 | 0/40 |
| report-Q11-8 | DuckDB | 15.73 | 83.0 | 0.00 | 0 | 0/40 |
| report-Q11-8 | stream-direct | 10.48 | 48.6 | 0.00 | 0 | 0/40 |
| report-Q11-8 | direct-index | 12.03 | 57.0 | 0.00 | 0 | 0/40 |
| report-Q11-8 | direct-index-next | 10.64 | 51.9 | 0.00 | 0 | 0/40 |
| report-Q11-8 | v47 | 11.38 | 52.2 | 0.00 | 0 | 0/40 |
| report-Q14-8 | DuckDB | 76.62 | 514.8 | 0.00 | 0 | 0/40 |
| report-Q14-8 | stream-direct | 43.72 | 223.5 | 0.00 | 0 | 0/40 |
| report-Q14-8 | direct-index | 44.25 | 226.8 | 0.00 | 0 | 0/40 |
| report-Q14-8 | direct-index-next | 44.58 | 224.2 | 0.00 | 0 | 0/40 |
| report-Q14-8 | v47 | 45.73 | 237.8 | 0.00 | 0 | 0/40 |
| report-Q15-8 | DuckDB | 60.67 | 399.9 | 0.00 | 0 | 0/40 |
| report-Q15-8 | stream-direct | 47.44 | 241.4 | 0.00 | 0 | 0/40 |
| report-Q15-8 | direct-index | 47.37 | 240.3 | 0.00 | 0 | 0/40 |
| report-Q15-8 | direct-index-next | 47.51 | 241.1 | 0.00 | 0 | 0/40 |
| report-Q15-8 | v47 | 48.95 | 253.6 | 0.00 | 0 | 0/40 |
| mix-high | DuckDB | 11.51 | 65.8 | 0.00 | 0 | 0/40 |
| mix-high | stream-direct | 15.80 | 93.2 | 0.00 | 0 | 0/40 |
| mix-high | direct-index | 16.05 | 93.4 | 0.00 | 0 | 0/40 |
| mix-high | direct-index-next | 15.87 | 93.3 | 0.00 | 0 | 0/40 |
| mix-high | v47 | 16.01 | 95.4 | 0.00 | 0 | 0/40 |
| mix-low | DuckDB | 12.58 | 68.0 | 0.00 | 0 | 0/40 |
| mix-low | stream-direct | 16.11 | 97.3 | 0.00 | 0 | 0/40 |
| mix-low | direct-index | 16.64 | 97.2 | 0.00 | 0 | 0/40 |
| mix-low | direct-index-next | 16.60 | 97.7 | 0.00 | 0 | 0/40 |
| mix-low | v47 | 16.40 | 98.0 | 0.00 | 0 | 0/40 |
| mix-dense | DuckDB | 5.97 | 27.0 | 0.00 | 0 | 0/40 |
| mix-dense | stream-direct | 11.49 | 71.5 | 0.00 | 0 | 0/40 |
| mix-dense | direct-index | 11.20 | 71.4 | 0.00 | 0 | 0/40 |
| mix-dense | direct-index-next | 11.31 | 72.8 | 0.00 | 0 | 0/40 |
| mix-dense | v47 | 11.12 | 72.3 | 0.00 | 0 | 0/40 |
| mix-long | DuckDB | 18.80 | 109.5 | 0.00 | 0 | 0/40 |
| mix-long | stream-direct | 18.12 | 105.7 | 0.00 | 0 | 0/40 |
| mix-long | direct-index | 20.78 | 122.8 | 0.00 | 0 | 0/40 |
| mix-long | direct-index-next | 18.80 | 111.2 | 0.00 | 0 | 0/40 |
| mix-long | v47 | 18.27 | 108.4 | 0.00 | 0 | 0/40 |
| mix-many | DuckDB | 13.47 | 76.3 | 0.00 | 0 | 0/40 |
| mix-many | stream-direct | 19.57 | 117.4 | 0.00 | 0 | 0/40 |
| mix-many | direct-index | 19.60 | 117.3 | 0.00 | 0 | 0/40 |
| mix-many | direct-index-next | 19.43 | 114.2 | 0.00 | 0 | 0/40 |
| mix-many | v47 | 19.51 | 117.7 | 0.00 | 0 | 0/40 |
| mix-both | DuckDB | 10.93 | 61.3 | 0.00 | 0 | 0/40 |
| mix-both | stream-direct | 15.40 | 89.5 | 0.00 | 0 | 0/40 |
| mix-both | direct-index | 15.47 | 89.5 | 0.00 | 0 | 0/40 |
| mix-both | direct-index-next | 15.68 | 91.3 | 0.00 | 0 | 0/40 |
| mix-both | v47 | 15.25 | 90.1 | 0.00 | 0 | 0/40 |
| composite-one | DuckDB | 19.75 | 123.0 | 0.00 | 0 | 0/40 |
| composite-one | stream-direct | 19.74 | 128.5 | 0.00 | 0 | 0/40 |
| composite-one | direct-index | 19.93 | 132.5 | 0.00 | 0 | 0/40 |
| composite-one | direct-index-next | 21.26 | 134.3 | 0.00 | 0 | 0/40 |
| composite-one | v47 | 20.42 | 133.0 | 0.00 | 0 | 0/40 |
| composite-sparse | DuckDB | 6.43 | 30.1 | 0.00 | 0 | 0/40 |
| composite-sparse | stream-direct | 5.44 | 31.2 | 0.00 | 0 | 0/40 |
| composite-sparse | direct-index | 5.34 | 30.8 | 0.00 | 0 | 0/40 |
| composite-sparse | direct-index-next | 5.51 | 31.5 | 0.00 | 0 | 0/40 |
| composite-sparse | v47 | 5.39 | 30.6 | 0.00 | 0 | 0/40 |
| composite-hot | DuckDB | 7.56 | 38.7 | 0.00 | 0 | 0/40 |
| composite-hot | stream-direct | 5.98 | 38.9 | 0.00 | 0 | 0/40 |
| composite-hot | direct-index | 6.20 | 39.7 | 0.00 | 0 | 0/40 |
| composite-hot | direct-index-next | 6.09 | 39.9 | 0.00 | 0 | 0/40 |
| composite-hot | v47 | 6.07 | 39.3 | 0.00 | 0 | 0/40 |
| composite-wide | DuckDB | 18.25 | 111.9 | 0.00 | 0 | 0/40 |
| composite-wide | stream-direct | 25.05 | 146.7 | 0.00 | 0 | 0/40 |
| composite-wide | direct-index | 25.35 | 147.1 | 0.00 | 0 | 0/40 |
| composite-wide | direct-index-next | 24.93 | 145.7 | 0.00 | 0 | 0/40 |
| composite-wide | v47 | 25.66 | 149.1 | 0.00 | 0 | 0/40 |
| distinct-one | DuckDB | 30.40 | 202.6 | 0.00 | 0 | 0/40 |
| distinct-one | stream-direct | 23.58 | 151.0 | 0.00 | 0 | 0/40 |
| distinct-one | direct-index | 23.40 | 147.7 | 0.00 | 0 | 0/40 |
| distinct-one | direct-index-next | 23.94 | 152.0 | 0.00 | 0 | 0/40 |
| distinct-one | v47 | 24.30 | 152.9 | 0.00 | 0 | 0/40 |
| distinct-wide | DuckDB | 17.42 | 110.8 | 0.00 | 0 | 0/40 |
| distinct-wide | stream-direct | 9.40 | 53.2 | 0.00 | 0 | 0/40 |
| distinct-wide | direct-index | 8.96 | 52.5 | 0.00 | 0 | 0/40 |
| distinct-wide | direct-index-next | 8.63 | 48.7 | 0.00 | 0 | 0/40 |
| distinct-wide | v47 | 9.65 | 52.4 | 0.00 | 0 | 0/40 |
| distinct-hot | DuckDB | 18.52 | 114.6 | 0.00 | 0 | 0/40 |
| distinct-hot | stream-direct | 9.32 | 52.9 | 0.00 | 0 | 0/40 |
| distinct-hot | direct-index | 8.73 | 51.0 | 0.00 | 0 | 0/40 |
| distinct-hot | direct-index-next | 8.83 | 52.3 | 0.00 | 0 | 0/40 |
| distinct-hot | v47 | 9.46 | 53.9 | 0.00 | 0 | 0/40 |
| distinct-sparse | DuckDB | 6.38 | 31.4 | 0.00 | 0 | 0/40 |
| distinct-sparse | stream-direct | 5.60 | 32.5 | 0.00 | 0 | 0/40 |
| distinct-sparse | direct-index | 5.75 | 32.5 | 0.00 | 0 | 0/40 |
| distinct-sparse | direct-index-next | 5.76 | 32.8 | 0.00 | 0 | 0/40 |
| distinct-sparse | v47 | 5.64 | 32.3 | 0.00 | 0 | 0/40 |
| pairs-runs | DuckDB | 16.75 | 105.9 | 0.00 | 0 | 0/40 |
| pairs-runs | stream-direct | 7.69 | 41.8 | 0.00 | 0 | 0/40 |
| pairs-runs | direct-index | 7.40 | 40.9 | 0.00 | 0 | 0/40 |
| pairs-runs | direct-index-next | 7.50 | 40.6 | 0.00 | 0 | 0/40 |
| pairs-runs | v47 | 7.74 | 41.3 | 0.00 | 0 | 0/40 |
| pairs-shuffled | DuckDB | 29.90 | 203.5 | 0.00 | 0 | 0/40 |
| pairs-shuffled | stream-direct | 21.18 | 124.1 | 0.00 | 0 | 0/40 |
| pairs-shuffled | direct-index | 20.11 | 117.0 | 0.00 | 0 | 0/40 |
| pairs-shuffled | direct-index-next | 19.38 | 115.7 | 0.00 | 0 | 0/40 |
| pairs-shuffled | v47 | 21.45 | 123.9 | 0.00 | 0 | 0/40 |
| pairs-taxi | DuckDB | 103.41 | 782.1 | 0.00 | 0 | 0/40 |
| pairs-taxi | stream-direct | 172.02 | 1099.1 | 0.00 | 0 | 0/40 |
| pairs-taxi | direct-index | 166.98 | 1065.5 | 0.00 | 0 | 0/40 |
| pairs-taxi | direct-index-next | 164.74 | 1049.0 | 0.00 | 0 | 0/40 |
| pairs-taxi | v47 | 173.13 | 1107.5 | 0.00 | 0 | 0/40 |
| pairs-quantity | DuckDB | 546.02 | 4274.1 | 0.00 | 0 | 0/40 |
| pairs-quantity | stream-direct | 596.96 | 4412.0 | 0.00 | 0 | 0/40 |
| pairs-quantity | direct-index | 548.97 | 4061.3 | 0.00 | 0 | 0/40 |
| pairs-quantity | direct-index-next | 598.77 | 4425.1 | 0.00 | 0 | 0/40 |
| pairs-quantity | v47 | 573.74 | 4222.9 | 0.00 | 0 | 0/40 |
| pairs-regions | DuckDB | 17.24 | 111.4 | 0.00 | 0 | 0/40 |
| pairs-regions | stream-direct | 21.17 | 102.1 | 0.00 | 0 | 0/40 |
| pairs-regions | direct-index | 20.48 | 98.3 | 0.00 | 0 | 0/40 |
| pairs-regions | direct-index-next | 20.22 | 95.4 | 0.00 | 0 | 0/40 |
| pairs-regions | v47 | 21.50 | 101.1 | 0.00 | 0 | 0/40 |
| pairs-engine | DuckDB | 36.58 | 227.5 | 0.00 | 0 | 0/40 |
| pairs-engine | stream-direct | 20.79 | 115.8 | 0.00 | 0 | 0/40 |
| pairs-engine | direct-index | 19.25 | 109.2 | 0.00 | 0 | 0/40 |
| pairs-engine | direct-index-next | 19.42 | 109.1 | 0.00 | 0 | 0/40 |
| pairs-engine | v47 | 20.33 | 113.2 | 0.00 | 0 | 0/40 |
| pairs-counter | DuckDB | 33.59 | 197.5 | 0.00 | 0 | 0/40 |
| pairs-counter | stream-direct | 16.09 | 85.2 | 0.00 | 0 | 0/40 |
| pairs-counter | direct-index | 15.58 | 82.9 | 0.00 | 0 | 0/40 |
| pairs-counter | direct-index-next | 16.48 | 87.4 | 0.00 | 0 | 0/40 |
| pairs-counter | v47 | 16.33 | 86.8 | 0.00 | 0 | 0/40 |
| pairs-refresh | DuckDB | 36.36 | 216.4 | 0.00 | 0 | 0/40 |
| pairs-refresh | stream-direct | 25.35 | 146.1 | 0.00 | 0 | 0/40 |
| pairs-refresh | direct-index | 24.51 | 134.8 | 0.00 | 0 | 0/40 |
| pairs-refresh | direct-index-next | 23.61 | 134.9 | 0.00 | 0 | 0/40 |
| pairs-refresh | v47 | 25.78 | 141.0 | 0.00 | 0 | 0/40 |
| self-many-group | DuckDB | 49.48 | 337.5 | 0.00 | 0 | 0/40 |
| self-many-group | stream-direct | 50.25 | 352.1 | 0.00 | 0 | 0/40 |
| self-many-group | direct-index | 52.14 | 350.2 | 0.00 | 0 | 0/40 |
| self-many-group | direct-index-next | 54.30 | 374.9 | 0.00 | 0 | 0/40 |
| self-many-group | v47 | 51.76 | 348.2 | 0.00 | 0 | 0/40 |
| self-spread-group | DuckDB | 20.98 | 129.2 | 0.00 | 0 | 0/40 |
| self-spread-group | stream-direct | 13.12 | 88.3 | 0.00 | 0 | 0/40 |
| self-spread-group | direct-index | 13.14 | 89.4 | 0.00 | 0 | 0/40 |
| self-spread-group | direct-index-next | 13.68 | 91.7 | 0.00 | 0 | 0/40 |
| self-spread-group | v47 | 12.88 | 88.5 | 0.00 | 0 | 0/40 |
| short-collisions-exact | DuckDB | 3.56 | 12.1 | 0.00 | 0 | 0/40 |
| short-collisions-exact | stream-direct | 2.73 | 15.8 | 0.00 | 0 | 0/40 |
| short-collisions-exact | direct-index | 2.87 | 15.9 | 0.00 | 0 | 0/40 |
| short-collisions-exact | direct-index-next | 2.72 | 15.7 | 0.00 | 0 | 0/40 |
| short-collisions-exact | v47 | 2.77 | 15.9 | 0.00 | 0 | 0/40 |

[combined48-a](combined48-a-stats.csv) · [combined48-b](combined48-b-stats.csv)
