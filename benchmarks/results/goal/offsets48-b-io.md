### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 59.75 | 225.6 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | direct-next | 26.41 | 119.0 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | ahead-next | 26.18 | 120.0 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | stream-direct | 26.05 | 117.4 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v47 | 26.38 | 119.6 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | DuckDB | 34.89 | 136.7 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | direct-next | 12.99 | 57.5 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | ahead-next | 12.89 | 57.4 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | stream-direct | 13.08 | 57.3 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | v47 | 12.89 | 57.8 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 427.55 | 3278.1 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | direct-next | 249.50 | 1785.7 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | ahead-next | 240.25 | 1747.6 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | stream-direct | 265.05 | 1931.5 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v47 | 247.09 | 1781.9 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | DuckDB | 449.03 | 3451.8 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | direct-next | 263.24 | 1938.5 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | ahead-next | 256.77 | 1891.8 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | stream-direct | 268.89 | 1952.2 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | v47 | 279.28 | 2023.9 | 0.00 | 0 | 0/20 |
| large-27-exact | DuckDB | 396.40 | 3046.9 | 0.00 | 0 | 0/20 |
| large-27-exact | direct-next | 823.74 | 6151.9 | 0.00 | 0 | 0/20 |
| large-27-exact | ahead-next | 884.36 | 6698.4 | 0.00 | 0 | 0/20 |
| large-27-exact | stream-direct | 830.58 | 6267.5 | 0.00 | 0 | 0/20 |
| large-27-exact | v47 | 879.44 | 6591.6 | 0.00 | 0 | 0/20 |
| large-17-group | DuckDB | 237.81 | 1828.3 | 0.00 | 0 | 0/20 |
| large-17-group | direct-next | 364.87 | 2627.1 | 0.00 | 0 | 0/20 |
| large-17-group | ahead-next | 366.57 | 2639.3 | 0.00 | 0 | 0/20 |
| large-17-group | stream-direct | 436.72 | 3263.3 | 0.00 | 0 | 0/20 |
| large-17-group | v47 | 406.20 | 2961.9 | 0.00 | 0 | 0/20 |
| large-8-exact | DuckDB | 79.32 | 586.8 | 0.00 | 0 | 0/20 |
| large-8-exact | direct-next | 109.91 | 747.1 | 0.00 | 0 | 0/20 |
| large-8-exact | ahead-next | 115.12 | 779.6 | 0.00 | 0 | 0/20 |
| large-8-exact | stream-direct | 130.96 | 904.0 | 0.00 | 0 | 0/20 |
| large-8-exact | v47 | 130.91 | 904.7 | 0.00 | 0 | 0/20 |
| large-4-exact | DuckDB | 39.61 | 272.8 | 0.00 | 0 | 0/20 |
| large-4-exact | direct-next | 50.69 | 340.9 | 0.00 | 0 | 0/20 |
| large-4-exact | ahead-next | 51.26 | 342.9 | 0.00 | 0 | 0/20 |
| large-4-exact | stream-direct | 49.99 | 336.3 | 0.00 | 0 | 0/20 |
| large-4-exact | v47 | 50.95 | 338.4 | 0.00 | 0 | 0/20 |
| self-dict-group | DuckDB | 6.10 | 31.2 | 0.00 | 0 | 0/20 |
| self-dict-group | direct-next | 4.02 | 26.0 | 0.00 | 0 | 0/20 |
| self-dict-group | ahead-next | 3.98 | 26.2 | 0.00 | 0 | 0/20 |
| self-dict-group | stream-direct | 3.92 | 25.8 | 0.00 | 0 | 0/20 |
| self-dict-group | v47 | 4.00 | 25.9 | 0.00 | 0 | 0/20 |
| self-spread-group | DuckDB | 19.74 | 116.6 | 0.00 | 0 | 0/20 |
| self-spread-group | direct-next | 12.94 | 87.6 | 0.00 | 0 | 0/20 |
| self-spread-group | ahead-next | 13.00 | 88.3 | 0.00 | 0 | 0/20 |
| self-spread-group | stream-direct | 12.58 | 86.4 | 0.00 | 0 | 0/20 |
| self-spread-group | v47 | 12.19 | 82.7 | 0.00 | 0 | 0/20 |
| self-hot-group | DuckDB | 20.24 | 127.7 | 0.00 | 0 | 0/20 |
| self-hot-group | direct-next | 14.27 | 99.3 | 0.00 | 0 | 0/20 |
| self-hot-group | ahead-next | 14.11 | 98.4 | 0.00 | 0 | 0/20 |
| self-hot-group | stream-direct | 13.99 | 96.5 | 0.00 | 0 | 0/20 |
| self-hot-group | v47 | 13.62 | 93.0 | 0.00 | 0 | 0/20 |
| self-many-group | DuckDB | 40.85 | 280.9 | 0.00 | 0 | 0/20 |
| self-many-group | direct-next | 45.51 | 321.6 | 0.00 | 0 | 0/20 |
| self-many-group | ahead-next | 45.67 | 319.6 | 0.00 | 0 | 0/20 |
| self-many-group | stream-direct | 45.46 | 316.4 | 0.00 | 0 | 0/20 |
| self-many-group | v47 | 44.73 | 312.1 | 0.00 | 0 | 0/20 |
| self-many-exact | DuckDB | 36.94 | 248.9 | 0.00 | 0 | 0/20 |
| self-many-exact | direct-next | 29.78 | 205.9 | 0.00 | 0 | 0/20 |
| self-many-exact | ahead-next | 29.22 | 204.4 | 0.00 | 0 | 0/20 |
| self-many-exact | stream-direct | 29.05 | 200.3 | 0.00 | 0 | 0/20 |
| self-many-exact | v47 | 29.27 | 197.1 | 0.00 | 0 | 0/20 |
| distinct-sparse | DuckDB | 6.49 | 32.2 | 0.00 | 0 | 2/20 |
| distinct-sparse | direct-next | 5.72 | 32.0 | 0.00 | 0 | 0/20 |
| distinct-sparse | ahead-next | 5.71 | 32.4 | 0.00 | 0 | 0/20 |
| distinct-sparse | stream-direct | 5.83 | 31.8 | 0.00 | 0 | 0/20 |
| distinct-sparse | v47 | 5.73 | 32.7 | 0.00 | 0 | 0/20 |
| distinct-hot | DuckDB | 25.14 | 153.3 | 0.00 | 0 | 0/20 |
| distinct-hot | direct-next | 10.75 | 60.1 | 0.00 | 0 | 0/20 |
| distinct-hot | ahead-next | 10.51 | 62.8 | 0.00 | 0 | 0/20 |
| distinct-hot | stream-direct | 10.12 | 56.6 | 0.00 | 0 | 0/20 |
| distinct-hot | v47 | 10.20 | 60.6 | 0.00 | 0 | 0/20 |
| distinct-wide | DuckDB | 20.65 | 125.4 | 0.00 | 0 | 0/20 |
| distinct-wide | direct-next | 10.73 | 63.6 | 0.00 | 0 | 0/20 |
| distinct-wide | ahead-next | 11.72 | 66.2 | 0.00 | 0 | 0/20 |
| distinct-wide | stream-direct | 12.53 | 67.0 | 0.00 | 0 | 0/20 |
| distinct-wide | v47 | 12.98 | 74.5 | 0.00 | 0 | 0/20 |
| distinct-one | DuckDB | 31.58 | 207.8 | 0.00 | 0 | 0/20 |
| distinct-one | direct-next | 24.00 | 153.6 | 0.00 | 0 | 0/20 |
| distinct-one | ahead-next | 25.73 | 164.5 | 0.00 | 0 | 0/20 |
| distinct-one | stream-direct | 24.09 | 153.4 | 0.00 | 0 | 0/20 |
| distinct-one | v47 | 24.53 | 157.6 | 0.00 | 0 | 0/20 |
| composite-wide | DuckDB | 20.31 | 122.2 | 0.00 | 0 | 0/20 |
| composite-wide | direct-next | 26.80 | 157.4 | 0.00 | 0 | 0/20 |
| composite-wide | ahead-next | 28.74 | 163.7 | 0.00 | 0 | 0/20 |
| composite-wide | stream-direct | 26.58 | 158.6 | 0.00 | 0 | 0/20 |
| composite-wide | v47 | 26.12 | 155.4 | 0.00 | 0 | 0/20 |
| composite-hot | DuckDB | 7.68 | 38.6 | 0.00 | 0 | 0/20 |
| composite-hot | direct-next | 5.86 | 39.4 | 0.00 | 0 | 0/20 |
| composite-hot | ahead-next | 6.03 | 40.1 | 0.00 | 0 | 0/20 |
| composite-hot | stream-direct | 5.98 | 39.0 | 0.00 | 0 | 0/20 |
| composite-hot | v47 | 5.81 | 38.6 | 0.00 | 0 | 0/20 |
| composite-one | DuckDB | 17.70 | 110.0 | 0.00 | 0 | 0/20 |
| composite-one | direct-next | 18.55 | 119.9 | 0.00 | 0 | 0/20 |
| composite-one | ahead-next | 18.37 | 122.0 | 0.00 | 0 | 0/20 |
| composite-one | stream-direct | 18.08 | 120.9 | 0.00 | 0 | 0/20 |
| composite-one | v47 | 18.08 | 120.7 | 0.00 | 0 | 0/20 |
| mix-many | DuckDB | 11.64 | 63.9 | 0.00 | 0 | 0/20 |
| mix-many | direct-next | 17.78 | 103.8 | 0.00 | 0 | 0/20 |
| mix-many | ahead-next | 17.25 | 104.8 | 0.00 | 0 | 0/20 |
| mix-many | stream-direct | 17.57 | 107.6 | 0.00 | 0 | 0/20 |
| mix-many | v47 | 18.04 | 106.7 | 0.00 | 0 | 0/20 |
| mix-low | DuckDB | 11.03 | 62.5 | 0.00 | 0 | 0/20 |
| mix-low | direct-next | 15.27 | 90.0 | 0.00 | 0 | 0/20 |
| mix-low | ahead-next | 15.36 | 88.6 | 0.00 | 0 | 0/20 |
| mix-low | stream-direct | 15.43 | 88.9 | 0.00 | 0 | 0/20 |
| mix-low | v47 | 15.23 | 89.9 | 0.00 | 0 | 0/20 |
| mix-high | DuckDB | 12.06 | 68.0 | 0.00 | 0 | 0/20 |
| mix-high | direct-next | 17.30 | 103.8 | 0.00 | 0 | 0/20 |
| mix-high | ahead-next | 17.39 | 104.7 | 0.00 | 0 | 0/20 |
| mix-high | stream-direct | 17.18 | 106.0 | 0.00 | 0 | 0/20 |
| mix-high | v47 | 16.34 | 98.5 | 0.00 | 0 | 0/20 |
| short-collisions-exact | DuckDB | 3.23 | 11.2 | 0.00 | 0 | 0/20 |
| short-collisions-exact | direct-next | 3.00 | 16.3 | 0.00 | 0 | 0/20 |
| short-collisions-exact | ahead-next | 2.99 | 16.1 | 0.00 | 0 | 0/20 |
| short-collisions-exact | stream-direct | 3.04 | 16.3 | 0.00 | 0 | 0/20 |
| short-collisions-exact | v47 | 3.12 | 16.2 | 0.00 | 0 | 0/20 |
| exact-Title-8 | DuckDB | 191.61 | 1265.1 | 0.00 | 0 | 0/20 |
| exact-Title-8 | direct-next | 123.83 | 761.2 | 0.00 | 0 | 0/20 |
| exact-Title-8 | ahead-next | 125.20 | 808.9 | 0.00 | 0 | 0/20 |
| exact-Title-8 | stream-direct | 136.60 | 841.5 | 0.00 | 0 | 0/20 |
| exact-Title-8 | v47 | 139.05 | 835.5 | 0.00 | 0 | 0/20 |
| exact-URL-8 | DuckDB | 161.43 | 1091.4 | 0.00 | 0 | 0/20 |
| exact-URL-8 | direct-next | 116.09 | 710.0 | 0.00 | 0 | 0/20 |
| exact-URL-8 | ahead-next | 117.44 | 697.6 | 0.00 | 0 | 0/20 |
| exact-URL-8 | stream-direct | 113.18 | 696.8 | 0.00 | 0 | 0/20 |
| exact-URL-8 | v47 | 121.55 | 717.7 | 0.00 | 0 | 0/20 |
| top8 | DuckDB | 42.29 | 262.5 | 0.00 | 0 | 0/20 |
| top8 | direct-next | 32.92 | 159.4 | 0.00 | 0 | 0/20 |
| top8 | ahead-next | 32.60 | 160.8 | 0.00 | 0 | 0/20 |
| top8 | stream-direct | 33.45 | 162.1 | 0.00 | 0 | 0/20 |
| top8 | v47 | 32.71 | 158.3 | 0.00 | 0 | 0/20 |
| phrases8 | DuckDB | 38.66 | 248.6 | 0.00 | 0 | 0/20 |
| phrases8 | direct-next | 29.22 | 155.1 | 0.00 | 0 | 0/20 |
| phrases8 | ahead-next | 28.71 | 151.7 | 0.00 | 0 | 0/20 |
| phrases8 | stream-direct | 28.64 | 153.9 | 0.00 | 0 | 0/20 |
| phrases8 | v47 | 28.28 | 152.5 | 0.00 | 0 | 0/20 |
| report-Q15-8 | DuckDB | 61.92 | 399.4 | 0.00 | 0 | 0/20 |
| report-Q15-8 | direct-next | 47.42 | 252.1 | 0.00 | 0 | 0/20 |
| report-Q15-8 | ahead-next | 48.65 | 252.8 | 0.00 | 0 | 0/20 |
| report-Q15-8 | stream-direct | 47.04 | 238.8 | 0.00 | 0 | 0/20 |
| report-Q15-8 | v47 | 49.47 | 259.9 | 0.00 | 0 | 0/20 |
| report-Q14-8 | DuckDB | 76.13 | 505.4 | 0.00 | 0 | 0/20 |
| report-Q14-8 | direct-next | 43.92 | 222.9 | 0.00 | 0 | 0/20 |
| report-Q14-8 | ahead-next | 46.17 | 235.5 | 0.00 | 0 | 0/20 |
| report-Q14-8 | stream-direct | 43.73 | 221.7 | 0.00 | 0 | 0/20 |
| report-Q14-8 | v47 | 44.65 | 229.6 | 0.00 | 0 | 0/20 |
| report-Q11-100 | DuckDB | 130.36 | 966.4 | 0.00 | 0 | 0/20 |
| report-Q11-100 | direct-next | 51.09 | 368.3 | 0.00 | 0 | 0/20 |
| report-Q11-100 | ahead-next | 52.71 | 373.2 | 0.00 | 0 | 0/20 |
| report-Q11-100 | stream-direct | 55.13 | 387.8 | 0.00 | 0 | 0/20 |
| report-Q11-100 | v47 | 54.94 | 382.4 | 0.00 | 0 | 0/20 |
| report-Q15-100 | DuckDB | 662.15 | 5036.6 | 0.00 | 0 | 0/20 |
| report-Q15-100 | direct-next | 393.12 | 2839.8 | 0.00 | 0 | 0/20 |
| report-Q15-100 | ahead-next | 403.32 | 2936.7 | 0.00 | 0 | 0/20 |
| report-Q15-100 | stream-direct | 359.28 | 2677.6 | 0.00 | 0 | 0/20 |
| report-Q15-100 | v47 | 399.72 | 2899.2 | 0.00 | 0 | 0/20 |
| report-Q14-100 | DuckDB | 1177.27 | 9127.9 | 8.08 | 0 | 12/20 |
| report-Q14-100 | direct-next | 418.27 | 2979.4 | 0.00 | 0 | 1/20 |
| report-Q14-100 | ahead-next | 429.41 | 3074.6 | 0.00 | 0 | 3/20 |
| report-Q14-100 | stream-direct | 418.03 | 3012.9 | 0.00 | 0 | 3/20 |
| report-Q14-100 | v47 | 472.61 | 3429.1 | 0.00 | 0 | 1/20 |

[offsets48-b](offsets48-b-stats.csv)
