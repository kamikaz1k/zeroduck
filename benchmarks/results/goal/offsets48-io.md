### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 60.65 | 250.2 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | stream-direct | 27.75 | 127.5 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | ahead-next | 27.00 | 127.9 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | direct-next | 27.62 | 124.9 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | v47 | 27.72 | 128.4 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | DuckDB | 34.64 | 138.1 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | stream-direct | 13.16 | 57.8 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | ahead-next | 12.98 | 57.4 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | direct-next | 12.94 | 57.5 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | v47 | 12.98 | 57.9 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | DuckDB | 447.84 | 3390.2 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | stream-direct | 274.33 | 1992.2 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | ahead-next | 241.34 | 1757.7 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | direct-next | 249.50 | 1768.1 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | v47 | 257.08 | 1858.3 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | DuckDB | 430.72 | 3306.5 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | stream-direct | 269.33 | 1952.2 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | ahead-next | 256.12 | 1851.8 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | direct-next | 263.24 | 1922.3 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | v47 | 280.15 | 2043.9 | 0.00 | 0 | 0/40 |
| report-Q14-100 | DuckDB | 1113.09 | 8568.0 | 5.31 | 0 | 30/40 |
| report-Q14-100 | stream-direct | 447.28 | 3237.1 | 0.00 | 0 | 5/40 |
| report-Q14-100 | ahead-next | 469.00 | 3368.9 | 0.00 | 0 | 6/40 |
| report-Q14-100 | direct-next | 418.27 | 2981.3 | 0.00 | 0 | 3/40 |
| report-Q14-100 | v47 | 482.95 | 3520.9 | 0.00 | 0 | 3/40 |
| report-Q15-100 | DuckDB | 689.90 | 5215.6 | 0.00 | 0 | 0/40 |
| report-Q15-100 | stream-direct | 401.37 | 2934.8 | 0.00 | 0 | 0/40 |
| report-Q15-100 | ahead-next | 418.90 | 3094.4 | 0.00 | 0 | 0/40 |
| report-Q15-100 | direct-next | 373.77 | 2716.2 | 0.00 | 0 | 0/40 |
| report-Q15-100 | v47 | 402.18 | 2909.4 | 0.00 | 0 | 0/40 |
| report-Q11-100 | DuckDB | 135.86 | 1014.6 | 0.00 | 0 | 0/40 |
| report-Q11-100 | stream-direct | 58.78 | 423.3 | 0.00 | 0 | 0/40 |
| report-Q11-100 | ahead-next | 55.36 | 389.1 | 0.00 | 0 | 0/40 |
| report-Q11-100 | direct-next | 55.54 | 394.3 | 0.00 | 0 | 0/40 |
| report-Q11-100 | v47 | 54.26 | 386.3 | 0.00 | 0 | 0/40 |
| report-Q14-8 | DuckDB | 77.67 | 510.4 | 0.00 | 0 | 0/40 |
| report-Q14-8 | stream-direct | 43.92 | 222.3 | 0.00 | 0 | 0/40 |
| report-Q14-8 | ahead-next | 46.48 | 235.2 | 0.00 | 0 | 0/40 |
| report-Q14-8 | direct-next | 44.79 | 224.3 | 0.00 | 0 | 0/40 |
| report-Q14-8 | v47 | 45.61 | 230.8 | 0.00 | 0 | 0/40 |
| report-Q15-8 | DuckDB | 61.23 | 392.8 | 0.00 | 0 | 0/40 |
| report-Q15-8 | stream-direct | 47.36 | 237.0 | 0.00 | 0 | 0/40 |
| report-Q15-8 | ahead-next | 49.31 | 256.6 | 0.00 | 0 | 0/40 |
| report-Q15-8 | direct-next | 47.36 | 248.9 | 0.00 | 0 | 0/40 |
| report-Q15-8 | v47 | 49.41 | 255.8 | 0.00 | 0 | 0/40 |
| phrases8 | DuckDB | 38.99 | 243.3 | 0.00 | 0 | 0/40 |
| phrases8 | stream-direct | 29.07 | 157.4 | 0.00 | 0 | 0/40 |
| phrases8 | ahead-next | 29.03 | 155.3 | 0.00 | 0 | 0/40 |
| phrases8 | direct-next | 29.27 | 155.3 | 0.00 | 0 | 0/40 |
| phrases8 | v47 | 29.11 | 154.4 | 0.00 | 0 | 0/40 |
| top8 | DuckDB | 42.44 | 269.6 | 0.00 | 0 | 0/40 |
| top8 | stream-direct | 33.53 | 164.0 | 0.00 | 0 | 0/40 |
| top8 | ahead-next | 33.71 | 163.1 | 0.00 | 0 | 0/40 |
| top8 | direct-next | 33.12 | 161.7 | 0.00 | 0 | 0/40 |
| top8 | v47 | 33.11 | 160.6 | 0.00 | 0 | 0/40 |
| exact-URL-8 | DuckDB | 164.52 | 1105.9 | 0.00 | 0 | 0/40 |
| exact-URL-8 | stream-direct | 118.50 | 728.5 | 0.00 | 0 | 0/40 |
| exact-URL-8 | ahead-next | 118.58 | 714.3 | 0.00 | 0 | 0/40 |
| exact-URL-8 | direct-next | 116.80 | 710.8 | 0.00 | 0 | 0/40 |
| exact-URL-8 | v47 | 111.78 | 685.3 | 0.00 | 0 | 0/40 |
| exact-Title-8 | DuckDB | 191.61 | 1284.2 | 0.00 | 0 | 0/40 |
| exact-Title-8 | stream-direct | 136.60 | 841.5 | 0.00 | 0 | 0/40 |
| exact-Title-8 | ahead-next | 129.72 | 816.7 | 0.00 | 0 | 0/40 |
| exact-Title-8 | direct-next | 138.48 | 835.8 | 0.00 | 0 | 0/40 |
| exact-Title-8 | v47 | 138.17 | 842.6 | 0.00 | 0 | 0/40 |
| short-collisions-exact | DuckDB | 3.54 | 12.5 | 0.00 | 0 | 0/40 |
| short-collisions-exact | stream-direct | 3.61 | 17.1 | 0.00 | 0 | 0/40 |
| short-collisions-exact | ahead-next | 3.38 | 16.3 | 0.00 | 0 | 0/40 |
| short-collisions-exact | direct-next | 3.57 | 16.8 | 0.00 | 0 | 0/40 |
| short-collisions-exact | v47 | 3.69 | 17.0 | 0.00 | 0 | 0/40 |
| mix-high | DuckDB | 12.28 | 67.0 | 0.00 | 0 | 0/40 |
| mix-high | stream-direct | 18.64 | 112.3 | 0.00 | 0 | 0/40 |
| mix-high | ahead-next | 17.51 | 106.4 | 0.00 | 0 | 0/40 |
| mix-high | direct-next | 17.67 | 106.3 | 0.00 | 0 | 0/40 |
| mix-high | v47 | 16.54 | 99.4 | 0.00 | 0 | 0/40 |
| mix-low | DuckDB | 11.43 | 65.5 | 0.00 | 0 | 0/40 |
| mix-low | stream-direct | 15.70 | 92.1 | 0.00 | 0 | 0/40 |
| mix-low | ahead-next | 15.70 | 92.2 | 0.00 | 0 | 0/40 |
| mix-low | direct-next | 15.76 | 91.3 | 0.00 | 0 | 0/40 |
| mix-low | v47 | 15.93 | 92.3 | 0.00 | 0 | 0/40 |
| mix-many | DuckDB | 12.47 | 71.9 | 0.00 | 0 | 0/40 |
| mix-many | stream-direct | 18.45 | 110.4 | 0.00 | 0 | 0/40 |
| mix-many | ahead-next | 17.86 | 106.9 | 0.00 | 0 | 0/40 |
| mix-many | direct-next | 18.88 | 115.1 | 0.00 | 0 | 0/40 |
| mix-many | v47 | 18.65 | 111.3 | 0.00 | 0 | 0/40 |
| composite-one | DuckDB | 17.94 | 111.0 | 0.00 | 0 | 0/40 |
| composite-one | stream-direct | 18.47 | 123.8 | 0.00 | 0 | 0/40 |
| composite-one | ahead-next | 18.57 | 124.0 | 0.00 | 0 | 0/40 |
| composite-one | direct-next | 18.64 | 122.6 | 0.00 | 0 | 0/40 |
| composite-one | v47 | 18.31 | 121.3 | 0.00 | 0 | 0/40 |
| composite-hot | DuckDB | 7.54 | 38.4 | 0.00 | 0 | 0/40 |
| composite-hot | stream-direct | 5.98 | 39.4 | 0.00 | 0 | 0/40 |
| composite-hot | ahead-next | 6.00 | 39.8 | 0.00 | 0 | 0/40 |
| composite-hot | direct-next | 5.94 | 39.6 | 0.00 | 0 | 0/40 |
| composite-hot | v47 | 5.95 | 39.4 | 0.00 | 0 | 0/40 |
| composite-wide | DuckDB | 19.86 | 123.3 | 0.00 | 0 | 0/40 |
| composite-wide | stream-direct | 26.98 | 157.2 | 0.00 | 0 | 0/40 |
| composite-wide | ahead-next | 27.34 | 159.8 | 0.00 | 0 | 0/40 |
| composite-wide | direct-next | 26.04 | 152.1 | 0.00 | 0 | 0/40 |
| composite-wide | v47 | 26.23 | 155.4 | 0.00 | 0 | 0/40 |
| distinct-one | DuckDB | 29.94 | 198.3 | 0.00 | 0 | 0/40 |
| distinct-one | stream-direct | 23.67 | 151.1 | 0.00 | 0 | 0/40 |
| distinct-one | ahead-next | 24.07 | 149.2 | 0.00 | 0 | 0/40 |
| distinct-one | direct-next | 23.60 | 149.1 | 0.00 | 0 | 0/40 |
| distinct-one | v47 | 23.26 | 150.4 | 0.00 | 0 | 0/40 |
| distinct-wide | DuckDB | 19.03 | 114.7 | 0.00 | 0 | 0/40 |
| distinct-wide | stream-direct | 11.43 | 65.9 | 0.00 | 0 | 0/40 |
| distinct-wide | ahead-next | 10.75 | 64.6 | 0.00 | 0 | 0/40 |
| distinct-wide | direct-next | 10.67 | 61.0 | 0.00 | 0 | 0/40 |
| distinct-wide | v47 | 11.81 | 70.4 | 0.00 | 0 | 0/40 |
| distinct-hot | DuckDB | 21.31 | 129.1 | 0.00 | 0 | 0/40 |
| distinct-hot | stream-direct | 9.96 | 56.3 | 0.00 | 0 | 0/40 |
| distinct-hot | ahead-next | 9.95 | 58.7 | 0.00 | 0 | 0/40 |
| distinct-hot | direct-next | 10.19 | 57.7 | 0.00 | 0 | 0/40 |
| distinct-hot | v47 | 9.68 | 56.4 | 0.00 | 0 | 0/40 |
| distinct-sparse | DuckDB | 6.53 | 32.4 | 0.00 | 0 | 5/40 |
| distinct-sparse | stream-direct | 5.95 | 33.1 | 0.00 | 0 | 0/40 |
| distinct-sparse | ahead-next | 5.77 | 32.6 | 0.00 | 0 | 0/40 |
| distinct-sparse | direct-next | 5.78 | 32.3 | 0.00 | 0 | 0/40 |
| distinct-sparse | v47 | 5.73 | 33.0 | 0.00 | 0 | 0/40 |
| self-many-exact | DuckDB | 37.87 | 253.8 | 0.00 | 0 | 0/40 |
| self-many-exact | stream-direct | 28.67 | 200.3 | 0.00 | 0 | 0/40 |
| self-many-exact | ahead-next | 29.62 | 204.1 | 0.00 | 0 | 0/40 |
| self-many-exact | direct-next | 30.10 | 207.6 | 0.00 | 0 | 0/40 |
| self-many-exact | v47 | 28.75 | 197.1 | 0.00 | 0 | 0/40 |
| self-many-group | DuckDB | 42.50 | 286.6 | 0.00 | 0 | 0/40 |
| self-many-group | stream-direct | 47.93 | 327.7 | 0.00 | 0 | 0/40 |
| self-many-group | ahead-next | 49.02 | 331.2 | 0.00 | 0 | 0/40 |
| self-many-group | direct-next | 45.97 | 323.8 | 0.00 | 0 | 0/40 |
| self-many-group | v47 | 46.70 | 317.7 | 0.00 | 0 | 0/40 |
| self-hot-group | DuckDB | 20.38 | 127.7 | 0.00 | 0 | 0/40 |
| self-hot-group | stream-direct | 14.00 | 96.2 | 0.00 | 0 | 0/40 |
| self-hot-group | ahead-next | 14.15 | 99.0 | 0.00 | 0 | 0/40 |
| self-hot-group | direct-next | 14.29 | 99.5 | 0.00 | 0 | 0/40 |
| self-hot-group | v47 | 13.61 | 94.4 | 0.00 | 0 | 0/40 |
| self-spread-group | DuckDB | 21.70 | 134.0 | 0.00 | 0 | 0/40 |
| self-spread-group | stream-direct | 14.05 | 94.3 | 0.00 | 0 | 0/40 |
| self-spread-group | ahead-next | 13.97 | 96.4 | 0.00 | 0 | 0/40 |
| self-spread-group | direct-next | 14.42 | 99.2 | 0.00 | 0 | 0/40 |
| self-spread-group | v47 | 14.11 | 95.8 | 0.00 | 0 | 0/40 |
| self-dict-group | DuckDB | 6.15 | 31.4 | 0.00 | 0 | 0/40 |
| self-dict-group | stream-direct | 4.00 | 26.1 | 0.00 | 0 | 0/40 |
| self-dict-group | ahead-next | 4.08 | 26.8 | 0.00 | 0 | 0/40 |
| self-dict-group | direct-next | 4.04 | 26.0 | 0.00 | 0 | 0/40 |
| self-dict-group | v47 | 4.05 | 26.1 | 0.00 | 0 | 0/40 |
| large-4-exact | DuckDB | 39.96 | 279.6 | 0.00 | 0 | 0/40 |
| large-4-exact | stream-direct | 52.25 | 341.8 | 0.00 | 0 | 0/40 |
| large-4-exact | ahead-next | 51.93 | 344.3 | 0.00 | 0 | 0/40 |
| large-4-exact | direct-next | 54.49 | 350.6 | 0.00 | 0 | 0/40 |
| large-4-exact | v47 | 51.23 | 339.2 | 0.00 | 0 | 0/40 |
| large-8-exact | DuckDB | 79.81 | 586.9 | 0.00 | 0 | 0/40 |
| large-8-exact | stream-direct | 131.00 | 905.0 | 0.00 | 0 | 0/40 |
| large-8-exact | ahead-next | 112.85 | 760.5 | 0.00 | 0 | 0/40 |
| large-8-exact | direct-next | 110.12 | 748.8 | 0.00 | 0 | 0/40 |
| large-8-exact | v47 | 128.33 | 870.3 | 0.00 | 0 | 0/40 |
| large-17-group | DuckDB | 237.81 | 1828.3 | 0.00 | 0 | 0/40 |
| large-17-group | stream-direct | 400.98 | 2906.4 | 0.00 | 0 | 0/40 |
| large-17-group | ahead-next | 335.04 | 2428.6 | 0.00 | 0 | 0/40 |
| large-17-group | direct-next | 361.67 | 2594.5 | 0.00 | 0 | 0/40 |
| large-17-group | v47 | 401.97 | 2922.0 | 0.00 | 0 | 0/40 |
| large-27-exact | DuckDB | 379.40 | 2939.9 | 0.00 | 0 | 0/40 |
| large-27-exact | stream-direct | 890.85 | 6676.6 | 0.00 | 0 | 0/40 |
| large-27-exact | ahead-next | 816.27 | 6122.8 | 0.00 | 0 | 0/40 |
| large-27-exact | direct-next | 810.26 | 6076.9 | 0.00 | 0 | 0/40 |
| large-27-exact | v47 | 861.75 | 6407.0 | 0.00 | 0 | 0/40 |

[offsets48-a](offsets48-a-stats.csv) · [offsets48-b](offsets48-b-stats.csv)
