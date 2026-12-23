### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 56.00 | 220.4 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | direct-index-next | 26.10 | 117.6 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | direct-index | 26.29 | 119.3 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | stream-direct | 26.05 | 117.3 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v47 | 26.15 | 119.5 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | DuckDB | 35.30 | 146.9 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | direct-index-next | 13.16 | 58.6 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | direct-index | 13.32 | 59.2 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | stream-direct | 13.19 | 59.6 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | v47 | 13.35 | 59.3 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 444.75 | 3426.4 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | direct-index-next | 276.84 | 2024.3 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | direct-index | 270.19 | 1950.0 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | stream-direct | 258.63 | 1890.6 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v47 | 264.53 | 1919.7 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | DuckDB | 463.18 | 3561.8 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | direct-index-next | 262.39 | 1886.9 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | direct-index | 290.09 | 2096.3 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | stream-direct | 274.22 | 1969.6 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | v47 | 281.31 | 2046.3 | 0.00 | 0 | 0/20 |
| short-collisions-exact | DuckDB | 3.86 | 14.2 | 0.00 | 0 | 0/20 |
| short-collisions-exact | direct-index-next | 3.00 | 17.4 | 0.00 | 0 | 0/20 |
| short-collisions-exact | direct-index | 3.09 | 16.6 | 0.00 | 0 | 0/20 |
| short-collisions-exact | stream-direct | 3.40 | 17.2 | 0.00 | 0 | 0/20 |
| short-collisions-exact | v47 | 3.03 | 16.9 | 0.00 | 0 | 0/20 |
| self-spread-group | DuckDB | 19.52 | 124.4 | 0.00 | 0 | 0/20 |
| self-spread-group | direct-index-next | 12.99 | 87.7 | 0.00 | 0 | 0/20 |
| self-spread-group | direct-index | 12.66 | 86.0 | 0.00 | 0 | 0/20 |
| self-spread-group | stream-direct | 12.45 | 83.7 | 0.00 | 0 | 0/20 |
| self-spread-group | v47 | 12.37 | 84.2 | 0.00 | 0 | 0/20 |
| self-many-group | DuckDB | 50.24 | 338.9 | 0.00 | 0 | 0/20 |
| self-many-group | direct-index-next | 53.32 | 366.2 | 0.00 | 0 | 0/20 |
| self-many-group | direct-index | 52.68 | 360.3 | 0.00 | 0 | 0/20 |
| self-many-group | stream-direct | 49.86 | 349.4 | 0.00 | 0 | 0/20 |
| self-many-group | v47 | 48.51 | 329.9 | 0.00 | 0 | 0/20 |
| pairs-refresh | DuckDB | 37.77 | 226.6 | 0.00 | 0 | 0/20 |
| pairs-refresh | direct-index-next | 24.17 | 135.9 | 0.00 | 0 | 0/20 |
| pairs-refresh | direct-index | 28.44 | 157.0 | 0.00 | 0 | 0/20 |
| pairs-refresh | stream-direct | 26.72 | 153.7 | 0.00 | 0 | 0/20 |
| pairs-refresh | v47 | 29.87 | 158.0 | 0.00 | 0 | 0/20 |
| pairs-counter | DuckDB | 35.46 | 218.0 | 0.00 | 0 | 0/20 |
| pairs-counter | direct-index-next | 18.38 | 95.7 | 0.00 | 0 | 0/20 |
| pairs-counter | direct-index | 18.46 | 93.7 | 0.00 | 0 | 0/20 |
| pairs-counter | stream-direct | 18.05 | 99.1 | 0.00 | 0 | 0/20 |
| pairs-counter | v47 | 17.89 | 96.3 | 0.00 | 0 | 0/20 |
| pairs-engine | DuckDB | 37.08 | 232.1 | 0.00 | 0 | 0/20 |
| pairs-engine | direct-index-next | 19.59 | 110.8 | 0.00 | 0 | 0/20 |
| pairs-engine | direct-index | 20.06 | 113.9 | 0.00 | 0 | 0/20 |
| pairs-engine | stream-direct | 20.79 | 117.5 | 0.00 | 0 | 0/20 |
| pairs-engine | v47 | 21.26 | 116.3 | 0.00 | 0 | 0/20 |
| pairs-regions | DuckDB | 18.81 | 125.2 | 0.00 | 0 | 0/20 |
| pairs-regions | direct-index-next | 21.17 | 103.4 | 0.00 | 0 | 0/20 |
| pairs-regions | direct-index | 21.49 | 106.9 | 0.00 | 0 | 0/20 |
| pairs-regions | stream-direct | 22.15 | 108.0 | 0.00 | 0 | 0/20 |
| pairs-regions | v47 | 22.13 | 105.7 | 0.00 | 0 | 0/20 |
| pairs-quantity | DuckDB | 557.21 | 4383.1 | 0.00 | 0 | 0/20 |
| pairs-quantity | direct-index-next | 616.80 | 4531.4 | 0.00 | 0 | 0/20 |
| pairs-quantity | direct-index | 629.20 | 4612.4 | 0.00 | 0 | 0/20 |
| pairs-quantity | stream-direct | 597.40 | 4416.6 | 0.00 | 0 | 0/20 |
| pairs-quantity | v47 | 674.12 | 5041.0 | 0.00 | 0 | 0/20 |
| pairs-taxi | DuckDB | 105.42 | 802.7 | 0.00 | 0 | 0/20 |
| pairs-taxi | direct-index-next | 165.77 | 1037.5 | 0.00 | 0 | 0/20 |
| pairs-taxi | direct-index | 168.88 | 1068.8 | 0.00 | 0 | 0/20 |
| pairs-taxi | stream-direct | 173.36 | 1101.8 | 0.00 | 0 | 0/20 |
| pairs-taxi | v47 | 178.68 | 1118.9 | 0.00 | 0 | 0/20 |
| pairs-shuffled | DuckDB | 29.19 | 197.7 | 0.00 | 0 | 0/20 |
| pairs-shuffled | direct-index-next | 19.21 | 114.8 | 0.00 | 0 | 0/20 |
| pairs-shuffled | direct-index | 19.35 | 114.7 | 0.00 | 0 | 0/20 |
| pairs-shuffled | stream-direct | 21.00 | 122.6 | 0.00 | 0 | 0/20 |
| pairs-shuffled | v47 | 21.17 | 123.6 | 0.00 | 0 | 0/20 |
| pairs-runs | DuckDB | 15.89 | 103.9 | 0.00 | 0 | 0/20 |
| pairs-runs | direct-index-next | 7.23 | 39.8 | 0.00 | 0 | 0/20 |
| pairs-runs | direct-index | 7.20 | 39.6 | 0.00 | 0 | 0/20 |
| pairs-runs | stream-direct | 7.39 | 40.4 | 0.00 | 0 | 0/20 |
| pairs-runs | v47 | 7.30 | 40.6 | 0.00 | 0 | 0/20 |
| distinct-sparse | DuckDB | 6.25 | 31.1 | 0.00 | 0 | 0/20 |
| distinct-sparse | direct-index-next | 5.77 | 32.8 | 0.00 | 0 | 0/20 |
| distinct-sparse | direct-index | 5.78 | 32.2 | 0.00 | 0 | 0/20 |
| distinct-sparse | stream-direct | 5.47 | 31.4 | 0.00 | 0 | 0/20 |
| distinct-sparse | v47 | 5.61 | 31.9 | 0.00 | 0 | 0/20 |
| distinct-hot | DuckDB | 20.01 | 121.1 | 0.00 | 0 | 0/20 |
| distinct-hot | direct-index-next | 9.14 | 54.4 | 0.00 | 0 | 0/20 |
| distinct-hot | direct-index | 9.19 | 52.9 | 0.00 | 0 | 0/20 |
| distinct-hot | stream-direct | 10.12 | 58.8 | 0.00 | 0 | 0/20 |
| distinct-hot | v47 | 10.12 | 56.3 | 0.00 | 0 | 0/20 |
| distinct-wide | DuckDB | 18.85 | 112.9 | 0.00 | 0 | 0/20 |
| distinct-wide | direct-index-next | 9.21 | 54.1 | 0.00 | 0 | 0/20 |
| distinct-wide | direct-index | 8.35 | 46.0 | 0.00 | 0 | 0/20 |
| distinct-wide | stream-direct | 9.76 | 57.7 | 0.00 | 0 | 0/20 |
| distinct-wide | v47 | 10.84 | 65.9 | 0.00 | 0 | 0/20 |
| distinct-one | DuckDB | 29.68 | 189.1 | 0.00 | 0 | 0/20 |
| distinct-one | direct-index-next | 22.72 | 148.9 | 0.00 | 0 | 0/20 |
| distinct-one | direct-index | 23.82 | 149.9 | 0.00 | 0 | 0/20 |
| distinct-one | stream-direct | 23.58 | 150.1 | 0.00 | 0 | 0/20 |
| distinct-one | v47 | 24.01 | 150.7 | 0.00 | 0 | 0/20 |
| composite-wide | DuckDB | 17.75 | 110.0 | 0.00 | 0 | 0/20 |
| composite-wide | direct-index-next | 24.77 | 144.2 | 0.00 | 0 | 0/20 |
| composite-wide | direct-index | 24.94 | 145.6 | 0.00 | 0 | 0/20 |
| composite-wide | stream-direct | 24.84 | 145.7 | 0.00 | 0 | 0/20 |
| composite-wide | v47 | 25.84 | 150.7 | 0.00 | 0 | 0/20 |
| composite-hot | DuckDB | 8.13 | 43.3 | 0.00 | 0 | 0/20 |
| composite-hot | direct-index-next | 6.88 | 43.2 | 0.00 | 0 | 0/20 |
| composite-hot | direct-index | 6.67 | 42.6 | 0.00 | 0 | 0/20 |
| composite-hot | stream-direct | 7.09 | 42.8 | 0.00 | 0 | 0/20 |
| composite-hot | v47 | 6.72 | 40.1 | 0.00 | 0 | 0/20 |
| composite-sparse | DuckDB | 6.00 | 28.7 | 0.00 | 0 | 0/20 |
| composite-sparse | direct-index-next | 5.48 | 30.5 | 0.00 | 0 | 0/20 |
| composite-sparse | direct-index | 5.27 | 30.0 | 0.00 | 0 | 0/20 |
| composite-sparse | stream-direct | 5.40 | 30.3 | 0.00 | 0 | 0/20 |
| composite-sparse | v47 | 5.32 | 30.3 | 0.00 | 0 | 0/20 |
| composite-one | DuckDB | 19.27 | 119.1 | 0.00 | 0 | 0/20 |
| composite-one | direct-index-next | 21.44 | 136.6 | 0.00 | 0 | 0/20 |
| composite-one | direct-index | 20.23 | 135.1 | 0.00 | 0 | 0/20 |
| composite-one | stream-direct | 19.74 | 129.7 | 0.00 | 0 | 0/20 |
| composite-one | v47 | 19.74 | 127.8 | 0.00 | 0 | 0/20 |
| mix-both | DuckDB | 10.97 | 62.3 | 0.00 | 0 | 0/20 |
| mix-both | direct-index-next | 15.53 | 89.7 | 0.00 | 0 | 0/20 |
| mix-both | direct-index | 15.49 | 90.1 | 0.00 | 0 | 0/20 |
| mix-both | stream-direct | 15.65 | 90.6 | 0.00 | 0 | 0/20 |
| mix-both | v47 | 15.58 | 91.4 | 0.00 | 0 | 0/20 |
| mix-many | DuckDB | 13.47 | 72.7 | 0.00 | 0 | 0/20 |
| mix-many | direct-index-next | 18.78 | 112.1 | 0.00 | 0 | 0/20 |
| mix-many | direct-index | 20.08 | 118.6 | 0.00 | 0 | 0/20 |
| mix-many | stream-direct | 19.57 | 117.4 | 0.00 | 0 | 0/20 |
| mix-many | v47 | 19.51 | 113.7 | 0.00 | 0 | 0/20 |
| mix-long | DuckDB | 15.80 | 96.0 | 0.00 | 0 | 0/20 |
| mix-long | direct-index-next | 17.51 | 106.0 | 0.00 | 0 | 0/20 |
| mix-long | direct-index | 17.94 | 108.0 | 0.00 | 0 | 0/20 |
| mix-long | stream-direct | 17.60 | 103.0 | 0.00 | 0 | 0/20 |
| mix-long | v47 | 17.12 | 99.1 | 0.00 | 0 | 0/20 |
| mix-dense | DuckDB | 5.93 | 27.0 | 0.00 | 0 | 0/20 |
| mix-dense | direct-index-next | 11.60 | 72.9 | 0.00 | 0 | 0/20 |
| mix-dense | direct-index | 11.27 | 71.9 | 0.00 | 0 | 0/20 |
| mix-dense | stream-direct | 11.92 | 72.3 | 0.00 | 0 | 0/20 |
| mix-dense | v47 | 11.22 | 73.4 | 0.00 | 0 | 0/20 |
| mix-low | DuckDB | 12.69 | 69.2 | 0.00 | 0 | 0/20 |
| mix-low | direct-index-next | 16.96 | 100.9 | 0.00 | 0 | 0/20 |
| mix-low | direct-index | 16.82 | 99.4 | 0.00 | 0 | 0/20 |
| mix-low | stream-direct | 16.26 | 98.7 | 0.00 | 0 | 0/20 |
| mix-low | v47 | 16.59 | 98.9 | 0.00 | 0 | 0/20 |
| mix-high | DuckDB | 11.49 | 65.8 | 0.00 | 0 | 0/20 |
| mix-high | direct-index-next | 16.46 | 97.9 | 0.00 | 0 | 0/20 |
| mix-high | direct-index | 16.38 | 98.0 | 0.00 | 0 | 0/20 |
| mix-high | stream-direct | 16.35 | 97.8 | 0.00 | 0 | 0/20 |
| mix-high | v47 | 16.16 | 96.0 | 0.00 | 0 | 0/20 |
| report-Q15-8 | DuckDB | 61.37 | 412.9 | 0.00 | 0 | 0/20 |
| report-Q15-8 | direct-index-next | 46.93 | 247.8 | 0.00 | 0 | 0/20 |
| report-Q15-8 | direct-index | 47.86 | 250.9 | 0.00 | 0 | 0/20 |
| report-Q15-8 | stream-direct | 47.66 | 247.8 | 0.00 | 0 | 0/20 |
| report-Q15-8 | v47 | 48.77 | 256.7 | 0.00 | 0 | 0/20 |
| report-Q14-8 | DuckDB | 75.87 | 517.4 | 0.00 | 0 | 0/20 |
| report-Q14-8 | direct-index-next | 42.88 | 219.6 | 0.00 | 0 | 0/20 |
| report-Q14-8 | direct-index | 43.53 | 223.9 | 0.00 | 0 | 0/20 |
| report-Q14-8 | stream-direct | 43.19 | 218.6 | 0.00 | 0 | 0/20 |
| report-Q14-8 | v47 | 45.04 | 227.8 | 0.00 | 0 | 0/20 |
| report-Q11-8 | DuckDB | 15.73 | 83.1 | 0.00 | 0 | 0/20 |
| report-Q11-8 | direct-index-next | 10.77 | 51.9 | 0.00 | 0 | 0/20 |
| report-Q11-8 | direct-index | 11.68 | 56.3 | 0.00 | 0 | 0/20 |
| report-Q11-8 | stream-direct | 10.41 | 48.4 | 0.00 | 0 | 0/20 |
| report-Q11-8 | v47 | 11.53 | 52.6 | 0.00 | 0 | 0/20 |
| report-Q9-8 | DuckDB | 33.98 | 204.4 | 0.00 | 0 | 0/20 |
| report-Q9-8 | direct-index-next | 25.19 | 126.1 | 0.00 | 0 | 0/20 |
| report-Q9-8 | direct-index | 25.40 | 126.9 | 0.00 | 0 | 0/20 |
| report-Q9-8 | stream-direct | 25.65 | 127.2 | 0.00 | 0 | 0/20 |
| report-Q9-8 | v47 | 26.10 | 129.1 | 0.00 | 0 | 0/20 |
| report-Q15-100 | DuckDB | 660.90 | 5081.2 | 0.00 | 0 | 0/20 |
| report-Q15-100 | direct-index-next | 334.50 | 2426.7 | 0.00 | 0 | 0/20 |
| report-Q15-100 | direct-index | 354.57 | 2566.7 | 0.00 | 0 | 0/20 |
| report-Q15-100 | stream-direct | 390.41 | 2881.9 | 0.00 | 0 | 0/20 |
| report-Q15-100 | v47 | 395.21 | 2927.0 | 0.00 | 0 | 0/20 |
| report-Q14-100 | DuckDB | 1070.02 | 8308.0 | 2.11 | 0 | 13/20 |
| report-Q14-100 | direct-index-next | 408.94 | 2942.6 | 0.00 | 0 | 1/20 |
| report-Q14-100 | direct-index | 404.49 | 2893.8 | 0.00 | 0 | 0/20 |
| report-Q14-100 | stream-direct | 441.70 | 3216.4 | 0.00 | 0 | 0/20 |
| report-Q14-100 | v47 | 414.29 | 3006.8 | 0.00 | 0 | 0/20 |
| report-Q11-100 | DuckDB | 124.46 | 931.3 | 0.00 | 0 | 0/20 |
| report-Q11-100 | direct-index-next | 50.85 | 362.1 | 0.00 | 0 | 0/20 |
| report-Q11-100 | direct-index | 51.42 | 362.0 | 0.00 | 0 | 0/20 |
| report-Q11-100 | stream-direct | 51.80 | 362.3 | 0.00 | 0 | 0/20 |
| report-Q11-100 | v47 | 51.04 | 358.2 | 0.00 | 0 | 0/20 |
| report-Q9-100 | DuckDB | 444.46 | 3440.2 | 0.00 | 0 | 0/20 |
| report-Q9-100 | direct-index-next | 221.39 | 1474.9 | 0.00 | 0 | 1/20 |
| report-Q9-100 | direct-index | 209.94 | 1388.9 | 0.00 | 0 | 2/20 |
| report-Q9-100 | stream-direct | 223.80 | 1455.7 | 0.00 | 0 | 0/20 |
| report-Q9-100 | v47 | 218.12 | 1444.5 | 0.00 | 0 | 0/20 |

[combined48-b](combined48-b-stats.csv)
