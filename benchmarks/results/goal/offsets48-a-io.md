### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 63.57 | 254.1 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | stream-direct | 28.50 | 135.6 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | ahead-next | 28.93 | 133.8 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | direct-next | 29.14 | 133.7 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v47 | 29.15 | 130.9 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | DuckDB | 34.58 | 139.3 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | stream-direct | 13.32 | 58.2 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | ahead-next | 13.05 | 57.7 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | direct-next | 12.91 | 57.5 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | v47 | 13.11 | 57.9 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 452.42 | 3448.0 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | stream-direct | 291.06 | 2109.1 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | ahead-next | 241.57 | 1757.7 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | direct-next | 250.67 | 1768.1 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v47 | 278.00 | 1994.7 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | DuckDB | 424.17 | 3257.7 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | stream-direct | 270.20 | 1943.2 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | ahead-next | 252.93 | 1833.0 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | direct-next | 264.01 | 1911.1 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | v47 | 283.81 | 2086.2 | 0.00 | 0 | 0/20 |
| report-Q14-100 | DuckDB | 1076.09 | 8295.8 | 4.57 | 0 | 18/20 |
| report-Q14-100 | stream-direct | 504.76 | 3625.8 | 0.00 | 0 | 2/20 |
| report-Q14-100 | ahead-next | 499.90 | 3659.9 | 0.00 | 0 | 3/20 |
| report-Q14-100 | direct-next | 419.03 | 2983.1 | 0.00 | 0 | 2/20 |
| report-Q14-100 | v47 | 490.77 | 3534.2 | 0.00 | 0 | 2/20 |
| report-Q15-100 | DuckDB | 693.48 | 5279.8 | 0.00 | 0 | 0/20 |
| report-Q15-100 | stream-direct | 422.48 | 3054.8 | 0.00 | 0 | 0/20 |
| report-Q15-100 | ahead-next | 442.42 | 3249.1 | 0.00 | 0 | 0/20 |
| report-Q15-100 | direct-next | 360.52 | 2653.5 | 0.00 | 0 | 0/20 |
| report-Q15-100 | v47 | 408.33 | 2967.3 | 0.00 | 0 | 0/20 |
| report-Q11-100 | DuckDB | 138.60 | 1046.7 | 0.00 | 0 | 0/20 |
| report-Q11-100 | stream-direct | 64.13 | 454.6 | 0.00 | 0 | 0/20 |
| report-Q11-100 | ahead-next | 56.96 | 408.9 | 0.00 | 0 | 0/20 |
| report-Q11-100 | direct-next | 60.57 | 419.3 | 0.00 | 0 | 0/20 |
| report-Q11-100 | v47 | 54.20 | 386.3 | 0.00 | 0 | 0/20 |
| report-Q14-8 | DuckDB | 80.08 | 522.9 | 0.00 | 0 | 0/20 |
| report-Q14-8 | stream-direct | 44.17 | 224.9 | 0.00 | 0 | 0/20 |
| report-Q14-8 | ahead-next | 46.79 | 234.8 | 0.00 | 0 | 0/20 |
| report-Q14-8 | direct-next | 46.18 | 227.9 | 0.00 | 0 | 0/20 |
| report-Q14-8 | v47 | 47.05 | 239.5 | 0.00 | 0 | 0/20 |
| report-Q15-8 | DuckDB | 60.46 | 388.7 | 0.00 | 0 | 0/20 |
| report-Q15-8 | stream-direct | 47.36 | 236.7 | 0.00 | 0 | 0/20 |
| report-Q15-8 | ahead-next | 49.45 | 260.8 | 0.00 | 0 | 0/20 |
| report-Q15-8 | direct-next | 47.36 | 241.0 | 0.00 | 0 | 0/20 |
| report-Q15-8 | v47 | 49.11 | 251.8 | 0.00 | 0 | 0/20 |
| phrases8 | DuckDB | 40.14 | 239.0 | 0.00 | 0 | 0/20 |
| phrases8 | stream-direct | 29.41 | 160.2 | 0.00 | 0 | 0/20 |
| phrases8 | ahead-next | 29.91 | 165.0 | 0.00 | 0 | 0/20 |
| phrases8 | direct-next | 29.75 | 155.3 | 0.00 | 0 | 0/20 |
| phrases8 | v47 | 29.18 | 155.1 | 0.00 | 0 | 0/20 |
| top8 | DuckDB | 44.06 | 278.1 | 0.00 | 0 | 0/20 |
| top8 | stream-direct | 33.63 | 164.7 | 0.00 | 0 | 0/20 |
| top8 | ahead-next | 34.23 | 166.3 | 0.00 | 0 | 0/20 |
| top8 | direct-next | 34.19 | 169.4 | 0.00 | 0 | 0/20 |
| top8 | v47 | 33.59 | 161.3 | 0.00 | 0 | 0/20 |
| exact-URL-8 | DuckDB | 166.79 | 1138.4 | 0.00 | 0 | 0/20 |
| exact-URL-8 | stream-direct | 124.66 | 744.9 | 0.00 | 0 | 0/20 |
| exact-URL-8 | ahead-next | 120.64 | 747.0 | 0.00 | 0 | 0/20 |
| exact-URL-8 | direct-next | 116.88 | 710.8 | 0.00 | 0 | 0/20 |
| exact-URL-8 | v47 | 110.18 | 664.4 | 0.00 | 0 | 0/20 |
| exact-Title-8 | DuckDB | 195.10 | 1317.5 | 0.00 | 0 | 0/20 |
| exact-Title-8 | stream-direct | 136.82 | 838.5 | 0.00 | 0 | 0/20 |
| exact-Title-8 | ahead-next | 142.81 | 857.9 | 0.00 | 0 | 0/20 |
| exact-Title-8 | direct-next | 157.31 | 977.2 | 0.00 | 0 | 0/20 |
| exact-Title-8 | v47 | 137.53 | 852.8 | 0.00 | 0 | 0/20 |
| short-collisions-exact | DuckDB | 4.05 | 13.6 | 0.00 | 0 | 0/20 |
| short-collisions-exact | stream-direct | 4.02 | 19.1 | 0.00 | 0 | 0/20 |
| short-collisions-exact | ahead-next | 3.83 | 17.9 | 0.00 | 0 | 0/20 |
| short-collisions-exact | direct-next | 4.06 | 18.0 | 0.00 | 0 | 0/20 |
| short-collisions-exact | v47 | 3.98 | 18.0 | 0.00 | 0 | 0/20 |
| mix-high | DuckDB | 12.37 | 67.0 | 0.00 | 0 | 0/20 |
| mix-high | stream-direct | 20.42 | 119.0 | 0.00 | 0 | 0/20 |
| mix-high | ahead-next | 17.61 | 106.6 | 0.00 | 0 | 0/20 |
| mix-high | direct-next | 18.97 | 112.3 | 0.00 | 0 | 0/20 |
| mix-high | v47 | 17.30 | 100.7 | 0.00 | 0 | 0/20 |
| mix-low | DuckDB | 12.88 | 72.5 | 0.00 | 0 | 0/20 |
| mix-low | stream-direct | 18.55 | 110.4 | 0.00 | 0 | 0/20 |
| mix-low | ahead-next | 16.67 | 103.3 | 0.00 | 0 | 0/20 |
| mix-low | direct-next | 18.60 | 111.7 | 0.00 | 0 | 0/20 |
| mix-low | v47 | 19.04 | 111.1 | 0.00 | 0 | 0/20 |
| mix-many | DuckDB | 14.41 | 80.5 | 0.00 | 0 | 0/20 |
| mix-many | stream-direct | 20.17 | 123.8 | 0.00 | 0 | 0/20 |
| mix-many | ahead-next | 18.71 | 112.9 | 0.00 | 0 | 0/20 |
| mix-many | direct-next | 19.85 | 121.3 | 0.00 | 0 | 0/20 |
| mix-many | v47 | 19.92 | 120.0 | 0.00 | 0 | 0/20 |
| composite-one | DuckDB | 18.07 | 112.6 | 0.00 | 0 | 0/20 |
| composite-one | stream-direct | 19.10 | 126.1 | 0.00 | 0 | 0/20 |
| composite-one | ahead-next | 18.64 | 126.0 | 0.00 | 0 | 0/20 |
| composite-one | direct-next | 18.96 | 125.2 | 0.00 | 0 | 0/20 |
| composite-one | v47 | 19.11 | 124.3 | 0.00 | 0 | 0/20 |
| composite-hot | DuckDB | 7.49 | 38.3 | 0.00 | 0 | 0/20 |
| composite-hot | stream-direct | 5.97 | 39.6 | 0.00 | 0 | 0/20 |
| composite-hot | ahead-next | 5.95 | 39.6 | 0.00 | 0 | 0/20 |
| composite-hot | direct-next | 6.09 | 40.9 | 0.00 | 0 | 0/20 |
| composite-hot | v47 | 6.05 | 39.6 | 0.00 | 0 | 0/20 |
| composite-wide | DuckDB | 19.43 | 124.0 | 0.00 | 0 | 0/20 |
| composite-wide | stream-direct | 26.98 | 157.2 | 0.00 | 0 | 0/20 |
| composite-wide | ahead-next | 25.90 | 155.6 | 0.00 | 0 | 0/20 |
| composite-wide | direct-next | 26.04 | 152.1 | 0.00 | 0 | 0/20 |
| composite-wide | v47 | 27.32 | 153.6 | 0.00 | 0 | 0/20 |
| distinct-one | DuckDB | 28.31 | 188.5 | 0.00 | 0 | 0/20 |
| distinct-one | stream-direct | 22.73 | 148.0 | 0.00 | 0 | 0/20 |
| distinct-one | ahead-next | 22.63 | 145.1 | 0.00 | 0 | 0/20 |
| distinct-one | direct-next | 23.03 | 147.6 | 0.00 | 0 | 0/20 |
| distinct-one | v47 | 22.34 | 144.7 | 0.00 | 0 | 0/20 |
| distinct-wide | DuckDB | 18.64 | 110.3 | 0.00 | 0 | 0/20 |
| distinct-wide | stream-direct | 11.12 | 65.9 | 0.00 | 0 | 0/20 |
| distinct-wide | ahead-next | 10.61 | 62.9 | 0.00 | 0 | 0/20 |
| distinct-wide | direct-next | 10.67 | 60.0 | 0.00 | 0 | 0/20 |
| distinct-wide | v47 | 10.49 | 60.3 | 0.00 | 0 | 0/20 |
| distinct-hot | DuckDB | 19.01 | 119.2 | 0.00 | 0 | 0/20 |
| distinct-hot | stream-direct | 9.88 | 56.3 | 0.00 | 0 | 0/20 |
| distinct-hot | ahead-next | 9.79 | 56.1 | 0.00 | 0 | 0/20 |
| distinct-hot | direct-next | 9.64 | 56.0 | 0.00 | 0 | 0/20 |
| distinct-hot | v47 | 9.36 | 55.4 | 0.00 | 0 | 0/20 |
| distinct-sparse | DuckDB | 6.53 | 32.6 | 0.00 | 0 | 3/20 |
| distinct-sparse | stream-direct | 6.18 | 34.7 | 0.00 | 0 | 0/20 |
| distinct-sparse | ahead-next | 5.82 | 32.9 | 0.00 | 0 | 0/20 |
| distinct-sparse | direct-next | 5.89 | 32.9 | 0.00 | 0 | 0/20 |
| distinct-sparse | v47 | 5.78 | 33.4 | 0.00 | 0 | 0/20 |
| self-many-exact | DuckDB | 38.06 | 257.0 | 0.00 | 0 | 0/20 |
| self-many-exact | stream-direct | 28.26 | 200.6 | 0.00 | 0 | 0/20 |
| self-many-exact | ahead-next | 29.70 | 204.1 | 0.00 | 0 | 0/20 |
| self-many-exact | direct-next | 30.59 | 209.8 | 0.00 | 0 | 0/20 |
| self-many-exact | v47 | 27.97 | 196.5 | 0.00 | 0 | 0/20 |
| self-many-group | DuckDB | 44.68 | 310.6 | 0.00 | 0 | 0/20 |
| self-many-group | stream-direct | 51.00 | 343.0 | 0.00 | 0 | 0/20 |
| self-many-group | ahead-next | 49.77 | 334.5 | 0.00 | 0 | 0/20 |
| self-many-group | direct-next | 48.82 | 333.4 | 0.00 | 0 | 0/20 |
| self-many-group | v47 | 48.17 | 327.2 | 0.00 | 0 | 0/20 |
| self-hot-group | DuckDB | 20.51 | 127.7 | 0.00 | 0 | 0/20 |
| self-hot-group | stream-direct | 14.00 | 96.2 | 0.00 | 0 | 0/20 |
| self-hot-group | ahead-next | 14.21 | 99.0 | 0.00 | 0 | 0/20 |
| self-hot-group | direct-next | 14.33 | 100.2 | 0.00 | 0 | 0/20 |
| self-hot-group | v47 | 13.59 | 95.5 | 0.00 | 0 | 0/20 |
| self-spread-group | DuckDB | 24.14 | 150.7 | 0.00 | 0 | 0/20 |
| self-spread-group | stream-direct | 15.33 | 101.7 | 0.00 | 0 | 0/20 |
| self-spread-group | ahead-next | 15.87 | 104.3 | 0.00 | 0 | 0/20 |
| self-spread-group | direct-next | 16.14 | 109.8 | 0.00 | 0 | 0/20 |
| self-spread-group | v47 | 15.92 | 104.4 | 0.00 | 0 | 0/20 |
| self-dict-group | DuckDB | 6.83 | 32.6 | 0.00 | 0 | 0/20 |
| self-dict-group | stream-direct | 4.19 | 26.3 | 0.00 | 0 | 0/20 |
| self-dict-group | ahead-next | 4.26 | 27.0 | 0.00 | 0 | 0/20 |
| self-dict-group | direct-next | 4.35 | 25.9 | 0.00 | 0 | 0/20 |
| self-dict-group | v47 | 4.08 | 26.5 | 0.00 | 0 | 0/20 |
| large-4-exact | DuckDB | 41.40 | 290.0 | 0.00 | 0 | 0/20 |
| large-4-exact | stream-direct | 56.70 | 369.1 | 0.00 | 0 | 0/20 |
| large-4-exact | ahead-next | 53.56 | 351.8 | 0.00 | 0 | 0/20 |
| large-4-exact | direct-next | 59.78 | 375.3 | 0.00 | 0 | 0/20 |
| large-4-exact | v47 | 54.95 | 350.3 | 0.00 | 0 | 0/20 |
| large-8-exact | DuckDB | 80.21 | 594.8 | 0.00 | 0 | 0/20 |
| large-8-exact | stream-direct | 133.78 | 925.2 | 0.00 | 0 | 0/20 |
| large-8-exact | ahead-next | 108.25 | 734.0 | 0.00 | 0 | 0/20 |
| large-8-exact | direct-next | 110.57 | 753.2 | 0.00 | 0 | 0/20 |
| large-8-exact | v47 | 127.04 | 857.0 | 0.00 | 0 | 0/20 |
| large-17-group | DuckDB | 243.42 | 1860.5 | 0.00 | 0 | 0/20 |
| large-17-group | stream-direct | 387.75 | 2827.7 | 0.00 | 0 | 0/20 |
| large-17-group | ahead-next | 328.05 | 2341.4 | 0.00 | 0 | 0/20 |
| large-17-group | direct-next | 347.08 | 2469.8 | 0.00 | 0 | 0/20 |
| large-17-group | v47 | 401.97 | 2922.0 | 0.00 | 0 | 0/20 |
| large-27-exact | DuckDB | 373.42 | 2888.2 | 0.00 | 0 | 0/20 |
| large-27-exact | stream-direct | 986.75 | 7535.2 | 0.00 | 0 | 0/20 |
| large-27-exact | ahead-next | 788.21 | 5867.2 | 0.00 | 0 | 0/20 |
| large-27-exact | direct-next | 805.09 | 6048.7 | 0.00 | 0 | 0/20 |
| large-27-exact | v47 | 832.38 | 6245.0 | 0.00 | 0 | 0/20 |

[offsets48-a](offsets48-a-stats.csv)
