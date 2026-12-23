### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 58.75 | 239.3 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | atom-publish | 28.86 | 132.4 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | atom-byte | 31.40 | 150.4 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | atom-pair | 29.66 | 134.2 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | slot-double | 28.27 | 129.8 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | DuckDB | 35.54 | 146.0 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | atom-publish | 13.35 | 59.8 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | atom-byte | 13.55 | 60.1 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | atom-pair | 12.80 | 58.3 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | slot-double | 13.27 | 59.6 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | DuckDB | 560.91 | 4255.7 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | atom-publish | 290.51 | 2138.2 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | atom-byte | 273.35 | 2005.1 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | atom-pair | 286.39 | 2124.3 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | slot-double | 274.79 | 2045.5 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | DuckDB | 488.83 | 3753.6 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | atom-publish | 297.97 | 2189.5 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | atom-byte | 273.93 | 2012.1 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | atom-pair | 342.84 | 2520.8 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | slot-double | 287.28 | 2117.1 | 0.00 | 0 | 0/10 |
| report-Q14-100 | DuckDB | 1118.18 | 8608.5 | 1.72 | 0 | 7/10 |
| report-Q14-100 | atom-publish | 542.95 | 3987.3 | 0.00 | 0 | 4/10 |
| report-Q14-100 | atom-byte | 479.54 | 3466.9 | 0.00 | 0 | 2/10 |
| report-Q14-100 | atom-pair | 574.67 | 4290.2 | 0.00 | 0 | 3/10 |
| report-Q14-100 | slot-double | 547.34 | 3963.2 | 0.00 | 0 | 5/10 |
| report-Q15-100 | DuckDB | 675.95 | 5229.3 | 0.00 | 0 | 0/10 |
| report-Q15-100 | atom-publish | 443.63 | 3284.9 | 0.00 | 0 | 0/10 |
| report-Q15-100 | atom-byte | 437.93 | 3298.0 | 0.00 | 0 | 0/10 |
| report-Q15-100 | atom-pair | 449.35 | 3326.0 | 0.00 | 0 | 0/10 |
| report-Q15-100 | slot-double | 456.77 | 3372.0 | 0.00 | 0 | 0/10 |
| phrases8 | DuckDB | 40.29 | 256.8 | 0.00 | 0 | 0/10 |
| phrases8 | atom-publish | 30.91 | 161.4 | 0.00 | 0 | 0/10 |
| phrases8 | atom-byte | 30.06 | 160.5 | 0.00 | 0 | 0/10 |
| phrases8 | atom-pair | 29.77 | 162.7 | 0.00 | 0 | 0/10 |
| phrases8 | slot-double | 29.34 | 168.0 | 0.00 | 0 | 0/10 |
| top8 | DuckDB | 61.37 | 393.6 | 0.00 | 0 | 0/10 |
| top8 | atom-publish | 41.68 | 239.8 | 0.00 | 0 | 0/10 |
| top8 | atom-byte | 44.23 | 219.4 | 0.00 | 0 | 0/10 |
| top8 | atom-pair | 36.47 | 186.6 | 0.00 | 0 | 0/10 |
| top8 | slot-double | 39.17 | 207.8 | 0.00 | 0 | 0/10 |
| report-Q14-8 | DuckDB | 134.44 | 913.2 | 0.00 | 0 | 0/10 |
| report-Q14-8 | atom-publish | 73.06 | 395.5 | 0.00 | 0 | 0/10 |
| report-Q14-8 | atom-byte | 125.11 | 812.6 | 0.00 | 0 | 0/10 |
| report-Q14-8 | atom-pair | 122.28 | 735.8 | 0.00 | 0 | 0/10 |
| report-Q14-8 | slot-double | 73.75 | 391.3 | 0.00 | 0 | 0/10 |
| report-Q15-8 | DuckDB | 71.76 | 471.1 | 0.00 | 0 | 0/10 |
| report-Q15-8 | atom-publish | 57.54 | 302.7 | 0.00 | 0 | 0/10 |
| report-Q15-8 | atom-byte | 57.93 | 313.4 | 0.00 | 0 | 0/10 |
| report-Q15-8 | atom-pair | 66.84 | 356.5 | 0.00 | 0 | 0/10 |
| report-Q15-8 | slot-double | 58.62 | 300.9 | 0.00 | 0 | 0/10 |
| self-many-exact | DuckDB | 38.11 | 269.8 | 0.00 | 0 | 0/10 |
| self-many-exact | atom-publish | 32.13 | 221.5 | 0.00 | 0 | 0/10 |
| self-many-exact | atom-byte | 32.09 | 221.4 | 0.00 | 0 | 0/10 |
| self-many-exact | atom-pair | 31.52 | 217.4 | 0.00 | 0 | 0/10 |
| self-many-exact | slot-double | 31.50 | 216.9 | 0.00 | 0 | 0/10 |
| self-many-group | DuckDB | 56.03 | 375.4 | 0.00 | 0 | 0/10 |
| self-many-group | atom-publish | 59.85 | 416.2 | 0.00 | 0 | 0/10 |
| self-many-group | atom-byte | 58.20 | 388.2 | 0.00 | 0 | 0/10 |
| self-many-group | atom-pair | 55.82 | 386.6 | 0.00 | 0 | 0/10 |
| self-many-group | slot-double | 57.16 | 404.1 | 0.00 | 0 | 0/10 |
| self-spread-group | DuckDB | 21.49 | 133.2 | 0.00 | 0 | 0/10 |
| self-spread-group | atom-publish | 13.96 | 95.0 | 0.00 | 0 | 0/10 |
| self-spread-group | atom-byte | 14.59 | 98.4 | 0.00 | 0 | 0/10 |
| self-spread-group | atom-pair | 13.81 | 96.0 | 0.00 | 0 | 0/10 |
| self-spread-group | slot-double | 13.99 | 93.4 | 0.00 | 0 | 0/10 |
| self-dict-group | DuckDB | 6.83 | 34.9 | 0.00 | 0 | 0/10 |
| self-dict-group | atom-publish | 4.45 | 27.9 | 0.00 | 0 | 0/10 |
| self-dict-group | atom-byte | 4.55 | 27.4 | 0.00 | 0 | 0/10 |
| self-dict-group | atom-pair | 4.47 | 27.2 | 0.00 | 0 | 0/10 |
| self-dict-group | slot-double | 4.43 | 28.0 | 0.00 | 0 | 0/10 |
| self-hot-group | DuckDB | 22.40 | 139.1 | 0.00 | 0 | 0/10 |
| self-hot-group | atom-publish | 14.55 | 101.1 | 0.00 | 0 | 0/10 |
| self-hot-group | atom-byte | 16.22 | 114.3 | 0.00 | 0 | 0/10 |
| self-hot-group | atom-pair | 16.11 | 114.2 | 0.00 | 0 | 0/10 |
| self-hot-group | slot-double | 14.54 | 101.7 | 0.00 | 0 | 0/10 |
| many-sparse-SNAPPY-group | DuckDB | 21.01 | 125.5 | 0.00 | 0 | 0/10 |
| many-sparse-SNAPPY-group | atom-publish | 22.93 | 144.8 | 0.00 | 0 | 0/10 |
| many-sparse-SNAPPY-group | atom-byte | 22.48 | 142.9 | 0.00 | 0 | 0/10 |
| many-sparse-SNAPPY-group | atom-pair | 24.13 | 151.0 | 0.00 | 0 | 0/10 |
| many-sparse-SNAPPY-group | slot-double | 24.71 | 152.0 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | DuckDB | 49.32 | 331.8 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | atom-publish | 85.32 | 600.6 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | atom-byte | 84.56 | 584.9 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | atom-pair | 84.40 | 579.1 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | slot-double | 88.33 | 609.7 | 0.00 | 0 | 0/10 |
| spread-dense-NONE-group | DuckDB | 23.10 | 144.4 | 0.00 | 0 | 0/10 |
| spread-dense-NONE-group | atom-publish | 17.56 | 122.0 | 0.00 | 0 | 0/10 |
| spread-dense-NONE-group | atom-byte | 17.33 | 118.3 | 0.00 | 0 | 0/10 |
| spread-dense-NONE-group | atom-pair | 17.13 | 120.3 | 0.00 | 0 | 0/10 |
| spread-dense-NONE-group | slot-double | 17.31 | 119.3 | 0.00 | 0 | 0/10 |
| exact-Title-8 | DuckDB | 242.66 | 1610.9 | 0.00 | 0 | 0/10 |
| exact-Title-8 | atom-publish | 163.79 | 1000.6 | 0.00 | 0 | 0/10 |
| exact-Title-8 | atom-byte | 151.38 | 998.8 | 0.00 | 0 | 0/10 |
| exact-Title-8 | atom-pair | 138.71 | 852.1 | 0.00 | 0 | 0/10 |
| exact-Title-8 | slot-double | 138.96 | 850.3 | 0.00 | 0 | 0/10 |
| exact-URL-8 | DuckDB | 160.84 | 1101.6 | 0.00 | 0 | 0/10 |
| exact-URL-8 | atom-publish | 119.15 | 733.4 | 0.00 | 0 | 0/10 |
| exact-URL-8 | atom-byte | 118.78 | 752.6 | 0.00 | 0 | 0/10 |
| exact-URL-8 | atom-pair | 121.93 | 721.5 | 0.00 | 0 | 0/10 |
| exact-URL-8 | slot-double | 138.62 | 915.4 | 0.00 | 0 | 0/10 |
| composite-wide | DuckDB | 34.77 | 213.5 | 0.00 | 0 | 0/10 |
| composite-wide | atom-publish | 42.35 | 258.8 | 0.00 | 0 | 0/10 |
| composite-wide | atom-byte | 49.90 | 306.1 | 0.00 | 0 | 0/10 |
| composite-wide | atom-pair | 43.34 | 279.2 | 0.00 | 0 | 0/10 |
| composite-wide | slot-double | 48.02 | 300.8 | 0.00 | 0 | 0/10 |
| composite-sparse | DuckDB | 12.76 | 55.2 | 0.00 | 0 | 0/10 |
| composite-sparse | atom-publish | 9.00 | 47.8 | 0.00 | 0 | 0/10 |
| composite-sparse | atom-byte | 11.77 | 61.1 | 0.00 | 0 | 0/10 |
| composite-sparse | atom-pair | 9.15 | 50.0 | 0.00 | 0 | 0/10 |
| composite-sparse | slot-double | 10.76 | 51.8 | 0.00 | 0 | 0/10 |
| composite-hot | DuckDB | 7.79 | 41.4 | 0.00 | 0 | 0/10 |
| composite-hot | atom-publish | 6.89 | 42.7 | 0.00 | 0 | 0/10 |
| composite-hot | atom-byte | 6.89 | 44.2 | 0.00 | 0 | 0/10 |
| composite-hot | atom-pair | 6.34 | 39.1 | 0.00 | 0 | 0/10 |
| composite-hot | slot-double | 6.82 | 43.3 | 0.00 | 0 | 0/10 |
| composite-one | DuckDB | 19.55 | 125.4 | 0.00 | 0 | 0/10 |
| composite-one | atom-publish | 22.43 | 143.5 | 0.00 | 0 | 0/10 |
| composite-one | atom-byte | 21.16 | 139.9 | 0.00 | 0 | 0/10 |
| composite-one | atom-pair | 20.00 | 131.0 | 0.00 | 0 | 0/10 |
| composite-one | slot-double | 20.54 | 135.5 | 0.00 | 0 | 0/10 |
| mix-high | DuckDB | 11.55 | 64.9 | 0.00 | 0 | 0/10 |
| mix-high | atom-publish | 15.99 | 96.2 | 0.00 | 0 | 0/10 |
| mix-high | atom-byte | 16.52 | 100.2 | 0.00 | 0 | 0/10 |
| mix-high | atom-pair | 16.98 | 103.4 | 0.00 | 0 | 0/10 |
| mix-high | slot-double | 17.95 | 104.5 | 0.00 | 0 | 0/10 |
| mix-dense | DuckDB | 6.88 | 27.9 | 0.00 | 0 | 0/10 |
| mix-dense | atom-publish | 11.72 | 73.8 | 0.00 | 0 | 0/10 |
| mix-dense | atom-byte | 12.21 | 77.5 | 0.00 | 0 | 0/10 |
| mix-dense | atom-pair | 11.15 | 65.3 | 0.00 | 0 | 0/10 |
| mix-dense | slot-double | 11.13 | 70.6 | 0.00 | 0 | 0/10 |
| mix-many | DuckDB | 12.76 | 72.4 | 0.00 | 0 | 0/10 |
| mix-many | atom-publish | 22.34 | 140.1 | 0.00 | 0 | 0/10 |
| mix-many | atom-byte | 19.79 | 120.2 | 0.00 | 0 | 0/10 |
| mix-many | atom-pair | 20.80 | 128.8 | 0.00 | 0 | 0/10 |
| mix-many | slot-double | 18.44 | 116.9 | 0.00 | 0 | 0/10 |
| distinct-wide | DuckDB | 18.38 | 115.1 | 0.00 | 0 | 0/10 |
| distinct-wide | atom-publish | 13.01 | 84.7 | 0.00 | 0 | 0/10 |
| distinct-wide | atom-byte | 10.50 | 65.5 | 0.00 | 0 | 0/10 |
| distinct-wide | atom-pair | 8.95 | 50.0 | 0.00 | 0 | 0/10 |
| distinct-wide | slot-double | 9.99 | 59.4 | 0.00 | 0 | 0/10 |
| distinct-sparse | DuckDB | 9.58 | 49.7 | 0.00 | 0 | 0/10 |
| distinct-sparse | atom-publish | 9.78 | 58.9 | 0.00 | 0 | 0/10 |
| distinct-sparse | atom-byte | 7.88 | 46.1 | 0.00 | 0 | 0/10 |
| distinct-sparse | atom-pair | 8.32 | 45.6 | 0.00 | 0 | 0/10 |
| distinct-sparse | slot-double | 9.51 | 51.3 | 0.00 | 0 | 0/10 |

[atom46-a](atom46-a-stats.csv)
