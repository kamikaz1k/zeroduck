### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 57.20 | 233.0 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | gate-alias | 27.34 | 125.5 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | gate-safe | 26.15 | 118.8 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | v45 | 26.69 | 120.9 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | DuckDB | 31.98 | 131.7 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | gate-alias | 12.75 | 57.4 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | gate-safe | 12.53 | 56.4 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v45 | 12.51 | 56.0 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | DuckDB | 384.98 | 2914.4 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | gate-alias | 243.24 | 1766.5 | 0.00 | 0 | 2/12 |
| Q6 distinct phrases | gate-safe | 254.75 | 1828.8 | 0.00 | 0 | 1/12 |
| Q6 distinct phrases | v45 | 263.44 | 1840.1 | 0.00 | 0 | 1/12 |
| Q13 phrase ranking | DuckDB | 395.99 | 3037.2 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | gate-alias | 266.37 | 1738.9 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | gate-safe | 291.61 | 1898.8 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | v45 | 294.52 | 1928.4 | 0.00 | 0 | 0/12 |
| phrases8 | DuckDB | 38.12 | 238.1 | 0.00 | 0 | 0/12 |
| phrases8 | gate-alias | 28.82 | 153.1 | 0.00 | 0 | 0/12 |
| phrases8 | gate-safe | 29.04 | 151.6 | 0.00 | 0 | 0/12 |
| phrases8 | v45 | 31.63 | 173.0 | 0.00 | 0 | 0/12 |
| top8 | DuckDB | 39.42 | 249.8 | 0.00 | 0 | 0/12 |
| top8 | gate-alias | 32.91 | 157.9 | 0.00 | 0 | 0/12 |
| top8 | gate-safe | 35.69 | 170.6 | 0.00 | 0 | 0/12 |
| top8 | v45 | 35.63 | 168.8 | 0.00 | 0 | 0/12 |
| self-many-exact | DuckDB | 37.99 | 253.3 | 0.00 | 0 | 0/12 |
| self-many-exact | gate-alias | 32.98 | 225.9 | 0.00 | 0 | 0/12 |
| self-many-exact | gate-safe | 31.33 | 213.8 | 0.00 | 0 | 0/12 |
| self-many-exact | v45 | 33.59 | 227.2 | 0.00 | 0 | 0/12 |
| self-many-group | DuckDB | 39.82 | 273.8 | 0.00 | 0 | 0/12 |
| self-many-group | gate-alias | 40.10 | 281.2 | 0.00 | 0 | 0/12 |
| self-many-group | gate-safe | 41.79 | 287.3 | 0.00 | 0 | 0/12 |
| self-many-group | v45 | 42.07 | 289.3 | 0.00 | 0 | 0/12 |
| self-dict-group | DuckDB | 6.36 | 31.3 | 0.00 | 0 | 0/12 |
| self-dict-group | gate-alias | 3.81 | 24.6 | 0.00 | 0 | 0/12 |
| self-dict-group | gate-safe | 3.80 | 25.0 | 0.00 | 0 | 0/12 |
| self-dict-group | v45 | 3.91 | 25.1 | 0.00 | 0 | 0/12 |
| self-dict-exact | DuckDB | 4.70 | 24.2 | 0.00 | 0 | 0/12 |
| self-dict-exact | gate-alias | 2.09 | 12.0 | 0.00 | 0 | 0/12 |
| self-dict-exact | gate-safe | 2.09 | 12.0 | 0.00 | 0 | 0/12 |
| self-dict-exact | v45 | 2.03 | 12.1 | 0.00 | 0 | 0/12 |
| self-spread-group | DuckDB | 20.45 | 122.7 | 0.00 | 0 | 0/12 |
| self-spread-group | gate-alias | 13.01 | 88.2 | 0.00 | 0 | 0/12 |
| self-spread-group | gate-safe | 12.88 | 87.2 | 0.00 | 0 | 0/12 |
| self-spread-group | v45 | 12.54 | 87.1 | 0.00 | 0 | 0/12 |
| self-spread-exact | DuckDB | 17.65 | 112.6 | 0.00 | 0 | 0/12 |
| self-spread-exact | gate-alias | 8.32 | 52.9 | 0.00 | 0 | 0/12 |
| self-spread-exact | gate-safe | 8.37 | 52.5 | 0.00 | 0 | 0/12 |
| self-spread-exact | v45 | 8.20 | 52.6 | 0.00 | 0 | 0/12 |
| self-hot-group | DuckDB | 19.11 | 122.8 | 0.00 | 0 | 0/12 |
| self-hot-group | gate-alias | 13.91 | 98.6 | 0.00 | 0 | 0/12 |
| self-hot-group | gate-safe | 13.82 | 95.8 | 0.00 | 0 | 0/12 |
| self-hot-group | v45 | 13.51 | 94.8 | 0.00 | 0 | 0/12 |
| self-hot-exact | DuckDB | 17.51 | 110.3 | 0.00 | 0 | 0/12 |
| self-hot-exact | gate-alias | 8.32 | 52.9 | 0.00 | 0 | 0/12 |
| self-hot-exact | gate-safe | 8.31 | 52.6 | 0.00 | 0 | 0/12 |
| self-hot-exact | v45 | 8.25 | 52.6 | 0.00 | 0 | 0/12 |
| many-dense-NONE-group | DuckDB | 44.29 | 292.2 | 0.00 | 0 | 0/12 |
| many-dense-NONE-group | gate-alias | 67.87 | 466.8 | 0.00 | 0 | 0/12 |
| many-dense-NONE-group | gate-safe | 66.15 | 463.1 | 0.00 | 0 | 0/12 |
| many-dense-NONE-group | v45 | 66.76 | 455.6 | 0.00 | 0 | 0/12 |
| many-sparse-SNAPPY-group | DuckDB | 17.29 | 111.3 | 0.00 | 0 | 0/12 |
| many-sparse-SNAPPY-group | gate-alias | 19.81 | 120.8 | 0.00 | 0 | 0/12 |
| many-sparse-SNAPPY-group | gate-safe | 19.18 | 119.4 | 0.00 | 0 | 0/12 |
| many-sparse-SNAPPY-group | v45 | 20.53 | 120.6 | 0.00 | 0 | 0/12 |
| exact-URL-8 | DuckDB | 139.40 | 946.4 | 0.00 | 0 | 0/12 |
| exact-URL-8 | gate-alias | 116.37 | 647.6 | 0.00 | 0 | 0/12 |
| exact-URL-8 | gate-safe | 106.05 | 637.4 | 0.00 | 0 | 0/12 |
| exact-URL-8 | v45 | 124.72 | 736.0 | 0.00 | 0 | 0/12 |
| exact-Title-8 | DuckDB | 171.57 | 1169.0 | 0.00 | 0 | 0/12 |
| exact-Title-8 | gate-alias | 125.98 | 759.2 | 0.00 | 0 | 0/12 |
| exact-Title-8 | gate-safe | 118.51 | 758.9 | 0.00 | 0 | 0/12 |
| exact-Title-8 | v45 | 127.47 | 757.8 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | DuckDB | 155.36 | 1074.0 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | gate-alias | 122.82 | 687.0 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | gate-safe | 117.26 | 711.1 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | v45 | 133.43 | 757.0 | 0.00 | 0 | 0/12 |

[arena46](arena46-stats.csv)
