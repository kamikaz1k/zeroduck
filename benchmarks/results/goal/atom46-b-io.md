### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 63.76 | 245.0 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | atom-pair | 28.94 | 134.6 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | atom-byte | 28.97 | 136.3 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | atom-publish | 28.41 | 140.3 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | slot-double | 27.98 | 136.1 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | DuckDB | 36.74 | 155.1 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | atom-pair | 13.31 | 60.7 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | atom-byte | 13.83 | 63.2 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | atom-publish | 13.24 | 60.2 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | slot-double | 13.71 | 60.4 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | DuckDB | 463.64 | 3551.6 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | atom-pair | 302.42 | 2180.9 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | atom-byte | 278.08 | 2056.6 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | atom-publish | 294.31 | 2175.1 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | slot-double | 303.44 | 2208.0 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | DuckDB | 553.55 | 4188.4 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | atom-pair | 357.69 | 2518.3 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | atom-byte | 336.61 | 2467.9 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | atom-publish | 331.23 | 2440.6 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | slot-double | 320.31 | 2321.0 | 0.00 | 0 | 0/10 |
| distinct-sparse | DuckDB | 8.93 | 45.1 | 0.00 | 0 | 0/10 |
| distinct-sparse | atom-pair | 7.74 | 44.6 | 0.00 | 0 | 0/10 |
| distinct-sparse | atom-byte | 9.82 | 51.2 | 0.00 | 0 | 0/10 |
| distinct-sparse | atom-publish | 8.83 | 47.6 | 0.00 | 0 | 0/10 |
| distinct-sparse | slot-double | 7.95 | 48.6 | 0.00 | 0 | 0/10 |
| distinct-wide | DuckDB | 23.46 | 148.2 | 0.00 | 0 | 0/10 |
| distinct-wide | atom-pair | 13.19 | 78.9 | 0.00 | 0 | 0/10 |
| distinct-wide | atom-byte | 14.59 | 84.3 | 0.00 | 0 | 0/10 |
| distinct-wide | atom-publish | 14.48 | 74.8 | 0.00 | 0 | 0/10 |
| distinct-wide | slot-double | 15.13 | 87.1 | 0.00 | 0 | 0/10 |
| mix-many | DuckDB | 12.29 | 68.9 | 0.00 | 0 | 0/10 |
| mix-many | atom-pair | 19.34 | 112.6 | 0.00 | 0 | 0/10 |
| mix-many | atom-byte | 21.08 | 129.0 | 0.00 | 0 | 0/10 |
| mix-many | atom-publish | 19.82 | 121.7 | 0.00 | 0 | 0/10 |
| mix-many | slot-double | 20.45 | 118.5 | 0.00 | 0 | 0/10 |
| mix-dense | DuckDB | 6.82 | 31.5 | 0.00 | 0 | 0/10 |
| mix-dense | atom-pair | 13.43 | 82.6 | 0.00 | 0 | 0/10 |
| mix-dense | atom-byte | 12.54 | 77.0 | 0.00 | 0 | 0/10 |
| mix-dense | atom-publish | 13.09 | 77.8 | 0.00 | 0 | 0/10 |
| mix-dense | slot-double | 12.56 | 79.1 | 0.00 | 0 | 0/10 |
| mix-high | DuckDB | 18.24 | 99.7 | 0.00 | 0 | 0/10 |
| mix-high | atom-pair | 22.36 | 142.3 | 0.00 | 0 | 0/10 |
| mix-high | atom-byte | 19.89 | 122.8 | 0.00 | 0 | 0/10 |
| mix-high | atom-publish | 26.41 | 158.2 | 0.00 | 0 | 0/10 |
| mix-high | slot-double | 25.51 | 159.9 | 0.00 | 0 | 0/10 |
| composite-one | DuckDB | 18.75 | 117.8 | 0.00 | 0 | 0/10 |
| composite-one | atom-pair | 20.29 | 134.4 | 0.00 | 0 | 0/10 |
| composite-one | atom-byte | 21.02 | 139.0 | 0.00 | 0 | 0/10 |
| composite-one | atom-publish | 21.12 | 137.1 | 0.00 | 0 | 0/10 |
| composite-one | slot-double | 20.44 | 133.1 | 0.00 | 0 | 0/10 |
| composite-hot | DuckDB | 8.01 | 41.5 | 0.00 | 0 | 0/10 |
| composite-hot | atom-pair | 6.49 | 38.9 | 0.00 | 0 | 0/10 |
| composite-hot | atom-byte | 7.08 | 43.8 | 0.00 | 0 | 0/10 |
| composite-hot | atom-publish | 6.72 | 42.8 | 0.00 | 0 | 0/10 |
| composite-hot | slot-double | 7.00 | 44.6 | 0.00 | 0 | 0/10 |
| composite-sparse | DuckDB | 6.27 | 29.6 | 0.00 | 0 | 0/10 |
| composite-sparse | atom-pair | 5.78 | 32.1 | 0.00 | 0 | 0/10 |
| composite-sparse | atom-byte | 5.68 | 32.4 | 0.00 | 0 | 0/10 |
| composite-sparse | atom-publish | 5.67 | 32.6 | 0.00 | 0 | 0/10 |
| composite-sparse | slot-double | 5.65 | 31.8 | 0.00 | 0 | 0/10 |
| composite-wide | DuckDB | 21.21 | 135.8 | 0.00 | 0 | 0/10 |
| composite-wide | atom-pair | 27.64 | 159.8 | 0.00 | 0 | 0/10 |
| composite-wide | atom-byte | 29.27 | 173.7 | 0.00 | 0 | 0/10 |
| composite-wide | atom-publish | 27.44 | 162.7 | 0.00 | 0 | 0/10 |
| composite-wide | slot-double | 27.96 | 170.1 | 0.00 | 0 | 0/10 |
| exact-URL-8 | DuckDB | 152.21 | 1050.8 | 0.00 | 0 | 0/10 |
| exact-URL-8 | atom-pair | 117.43 | 682.4 | 0.00 | 0 | 0/10 |
| exact-URL-8 | atom-byte | 120.84 | 709.9 | 0.00 | 0 | 0/10 |
| exact-URL-8 | atom-publish | 113.04 | 679.5 | 0.00 | 0 | 0/10 |
| exact-URL-8 | slot-double | 112.49 | 720.5 | 0.00 | 0 | 0/10 |
| exact-Title-8 | DuckDB | 201.54 | 1387.9 | 0.00 | 0 | 0/10 |
| exact-Title-8 | atom-pair | 125.52 | 780.2 | 0.00 | 0 | 0/10 |
| exact-Title-8 | atom-byte | 142.76 | 804.6 | 0.00 | 0 | 0/10 |
| exact-Title-8 | atom-publish | 143.28 | 876.0 | 0.00 | 0 | 0/10 |
| exact-Title-8 | slot-double | 130.40 | 805.0 | 0.00 | 0 | 0/10 |
| spread-dense-NONE-group | DuckDB | 22.26 | 140.7 | 0.00 | 0 | 0/10 |
| spread-dense-NONE-group | atom-pair | 16.84 | 115.6 | 0.00 | 0 | 0/10 |
| spread-dense-NONE-group | atom-byte | 16.89 | 115.7 | 0.00 | 0 | 0/10 |
| spread-dense-NONE-group | atom-publish | 16.93 | 116.3 | 0.00 | 0 | 0/10 |
| spread-dense-NONE-group | slot-double | 17.20 | 118.9 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | DuckDB | 49.96 | 358.0 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | atom-pair | 82.67 | 586.3 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | atom-byte | 93.80 | 635.3 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | atom-publish | 107.31 | 757.9 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | slot-double | 95.55 | 668.2 | 0.00 | 0 | 0/10 |
| many-sparse-SNAPPY-group | DuckDB | 18.70 | 119.7 | 0.00 | 0 | 0/10 |
| many-sparse-SNAPPY-group | atom-pair | 24.00 | 145.5 | 0.00 | 0 | 0/10 |
| many-sparse-SNAPPY-group | atom-byte | 21.29 | 131.8 | 0.00 | 0 | 0/10 |
| many-sparse-SNAPPY-group | atom-publish | 21.96 | 134.4 | 0.00 | 0 | 0/10 |
| many-sparse-SNAPPY-group | slot-double | 22.24 | 136.5 | 0.00 | 0 | 0/10 |
| self-hot-group | DuckDB | 22.57 | 147.7 | 0.00 | 0 | 0/10 |
| self-hot-group | atom-pair | 16.83 | 116.9 | 0.00 | 0 | 0/10 |
| self-hot-group | atom-byte | 16.75 | 118.8 | 0.00 | 0 | 0/10 |
| self-hot-group | atom-publish | 14.68 | 99.7 | 0.00 | 0 | 0/10 |
| self-hot-group | slot-double | 14.64 | 101.9 | 0.00 | 0 | 0/10 |
| self-dict-group | DuckDB | 6.43 | 32.4 | 0.00 | 0 | 0/10 |
| self-dict-group | atom-pair | 4.23 | 27.4 | 0.00 | 0 | 0/10 |
| self-dict-group | atom-byte | 4.31 | 28.1 | 0.00 | 0 | 0/10 |
| self-dict-group | atom-publish | 4.23 | 26.5 | 0.00 | 0 | 0/10 |
| self-dict-group | slot-double | 4.38 | 27.7 | 0.00 | 0 | 0/10 |
| self-spread-group | DuckDB | 23.66 | 147.2 | 0.00 | 0 | 0/10 |
| self-spread-group | atom-pair | 15.33 | 98.2 | 0.00 | 0 | 0/10 |
| self-spread-group | atom-byte | 15.82 | 106.0 | 0.00 | 0 | 0/10 |
| self-spread-group | atom-publish | 15.59 | 104.9 | 0.00 | 0 | 0/10 |
| self-spread-group | slot-double | 15.76 | 101.6 | 0.00 | 0 | 0/10 |
| self-many-group | DuckDB | 48.03 | 312.8 | 0.00 | 0 | 0/10 |
| self-many-group | atom-pair | 51.45 | 354.4 | 0.00 | 0 | 0/10 |
| self-many-group | atom-byte | 50.70 | 343.9 | 0.00 | 0 | 0/10 |
| self-many-group | atom-publish | 53.90 | 364.4 | 0.00 | 0 | 0/10 |
| self-many-group | slot-double | 53.80 | 371.0 | 0.00 | 0 | 0/10 |
| self-many-exact | DuckDB | 37.80 | 266.6 | 0.00 | 0 | 0/10 |
| self-many-exact | atom-pair | 31.88 | 219.9 | 0.00 | 0 | 0/10 |
| self-many-exact | atom-byte | 32.96 | 225.0 | 0.00 | 0 | 0/10 |
| self-many-exact | atom-publish | 32.26 | 224.8 | 0.00 | 0 | 0/10 |
| self-many-exact | slot-double | 32.54 | 225.0 | 0.00 | 0 | 0/10 |
| report-Q15-8 | DuckDB | 63.00 | 398.2 | 0.00 | 0 | 0/10 |
| report-Q15-8 | atom-pair | 54.66 | 301.5 | 0.00 | 0 | 0/10 |
| report-Q15-8 | atom-byte | 53.85 | 290.5 | 0.00 | 0 | 0/10 |
| report-Q15-8 | atom-publish | 58.77 | 310.4 | 0.00 | 0 | 0/10 |
| report-Q15-8 | slot-double | 52.40 | 281.6 | 0.00 | 0 | 0/10 |
| report-Q14-8 | DuckDB | 80.74 | 548.4 | 0.00 | 0 | 0/10 |
| report-Q14-8 | atom-pair | 48.78 | 260.7 | 0.00 | 0 | 0/10 |
| report-Q14-8 | atom-byte | 50.31 | 260.2 | 0.00 | 0 | 0/10 |
| report-Q14-8 | atom-publish | 48.55 | 258.1 | 0.00 | 0 | 0/10 |
| report-Q14-8 | slot-double | 49.12 | 266.9 | 0.00 | 0 | 0/10 |
| top8 | DuckDB | 47.21 | 295.1 | 0.00 | 0 | 0/10 |
| top8 | atom-pair | 32.41 | 174.3 | 0.00 | 0 | 0/10 |
| top8 | atom-byte | 33.38 | 169.5 | 0.00 | 0 | 0/10 |
| top8 | atom-publish | 33.47 | 171.1 | 0.00 | 0 | 0/10 |
| top8 | slot-double | 32.92 | 171.5 | 0.00 | 0 | 0/10 |
| phrases8 | DuckDB | 59.43 | 349.6 | 0.00 | 0 | 0/10 |
| phrases8 | atom-pair | 36.44 | 190.1 | 0.00 | 0 | 0/10 |
| phrases8 | atom-byte | 34.91 | 206.6 | 0.00 | 0 | 0/10 |
| phrases8 | atom-publish | 35.87 | 212.7 | 0.00 | 0 | 0/10 |
| phrases8 | slot-double | 32.74 | 190.4 | 0.00 | 0 | 0/10 |
| report-Q15-100 | DuckDB | 742.38 | 5714.5 | 0.00 | 0 | 0/10 |
| report-Q15-100 | atom-pair | 446.22 | 3345.8 | 0.00 | 0 | 0/10 |
| report-Q15-100 | atom-byte | 518.08 | 3923.8 | 0.00 | 0 | 0/10 |
| report-Q15-100 | atom-publish | 435.06 | 3262.1 | 0.00 | 0 | 0/10 |
| report-Q15-100 | slot-double | 447.05 | 3327.7 | 0.00 | 0 | 0/10 |
| report-Q14-100 | DuckDB | 1349.60 | 10345.2 | 29.37 | 0 | 8/10 |
| report-Q14-100 | atom-pair | 520.14 | 3779.9 | 0.00 | 0 | 0/10 |
| report-Q14-100 | atom-byte | 712.61 | 5319.1 | 0.00 | 0 | 0/10 |
| report-Q14-100 | atom-publish | 516.86 | 3786.1 | 0.00 | 0 | 0/10 |
| report-Q14-100 | slot-double | 467.93 | 3456.6 | 0.00 | 0 | 0/10 |

[atom46-b](atom46-b-stats.csv)
