### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 52.44 | 216.6 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | gate-alias | 26.05 | 119.9 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | v45 | 26.02 | 118.8 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | DuckDB | 33.47 | 133.8 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | gate-alias | 12.61 | 56.9 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v45 | 12.56 | 55.8 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | DuckDB | 358.77 | 2778.0 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | gate-alias | 250.72 | 1825.9 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | v45 | 268.43 | 1900.6 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | DuckDB | 403.35 | 3079.4 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | gate-alias | 271.57 | 1811.0 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | v45 | 310.23 | 2032.2 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | DuckDB | 140.16 | 979.0 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | gate-alias | 112.63 | 642.0 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | v45 | 128.25 | 729.4 | 0.00 | 0 | 0/12 |
| exact-Title-8 | DuckDB | 169.63 | 1145.9 | 0.00 | 0 | 0/12 |
| exact-Title-8 | gate-alias | 115.76 | 716.0 | 0.00 | 0 | 0/12 |
| exact-Title-8 | v45 | 127.64 | 759.1 | 0.00 | 0 | 0/12 |
| exact-URL-8 | DuckDB | 149.77 | 1021.1 | 0.00 | 0 | 0/12 |
| exact-URL-8 | gate-alias | 115.41 | 699.3 | 0.00 | 0 | 0/12 |
| exact-URL-8 | v45 | 137.39 | 756.4 | 0.00 | 0 | 0/12 |
| many-sparse-SNAPPY-group | DuckDB | 17.56 | 109.9 | 0.00 | 0 | 0/12 |
| many-sparse-SNAPPY-group | gate-alias | 19.82 | 118.5 | 0.00 | 0 | 0/12 |
| many-sparse-SNAPPY-group | v45 | 19.71 | 121.7 | 0.00 | 0 | 0/12 |
| many-dense-NONE-group | DuckDB | 45.53 | 318.2 | 0.00 | 0 | 0/12 |
| many-dense-NONE-group | gate-alias | 71.28 | 483.0 | 0.00 | 0 | 0/12 |
| many-dense-NONE-group | v45 | 74.32 | 492.9 | 0.00 | 0 | 0/12 |
| self-hot-exact | DuckDB | 23.54 | 157.6 | 0.00 | 0 | 0/12 |
| self-hot-exact | gate-alias | 10.49 | 66.0 | 0.00 | 0 | 0/12 |
| self-hot-exact | v45 | 10.59 | 65.4 | 0.00 | 0 | 0/12 |
| self-hot-group | DuckDB | 25.87 | 173.6 | 0.00 | 0 | 0/12 |
| self-hot-group | gate-alias | 16.43 | 108.0 | 0.00 | 0 | 0/12 |
| self-hot-group | v45 | 16.16 | 108.7 | 0.00 | 0 | 0/12 |
| self-spread-exact | DuckDB | 18.90 | 124.3 | 0.00 | 0 | 0/12 |
| self-spread-exact | gate-alias | 9.05 | 57.5 | 0.00 | 0 | 0/12 |
| self-spread-exact | v45 | 9.35 | 59.6 | 0.00 | 0 | 0/12 |
| self-spread-group | DuckDB | 19.04 | 120.1 | 0.00 | 0 | 0/12 |
| self-spread-group | gate-alias | 12.75 | 87.7 | 0.00 | 0 | 0/12 |
| self-spread-group | v45 | 13.85 | 88.8 | 0.00 | 0 | 0/12 |
| self-dict-exact | DuckDB | 4.54 | 24.0 | 0.00 | 0 | 0/12 |
| self-dict-exact | gate-alias | 2.08 | 11.9 | 0.00 | 0 | 0/12 |
| self-dict-exact | v45 | 2.02 | 12.0 | 0.00 | 0 | 0/12 |
| self-dict-group | DuckDB | 5.48 | 28.8 | 0.00 | 0 | 0/12 |
| self-dict-group | gate-alias | 3.70 | 23.9 | 0.00 | 0 | 0/12 |
| self-dict-group | v45 | 3.67 | 23.3 | 0.00 | 0 | 0/12 |
| self-many-group | DuckDB | 42.28 | 296.4 | 0.00 | 0 | 0/12 |
| self-many-group | gate-alias | 46.31 | 302.4 | 0.00 | 0 | 0/12 |
| self-many-group | v45 | 43.36 | 297.5 | 0.00 | 0 | 0/12 |
| self-many-exact | DuckDB | 36.49 | 244.8 | 0.00 | 0 | 0/12 |
| self-many-exact | gate-alias | 29.82 | 208.8 | 0.00 | 0 | 0/12 |
| self-many-exact | v45 | 31.36 | 216.5 | 0.00 | 0 | 0/12 |
| top8 | DuckDB | 43.52 | 271.1 | 0.00 | 0 | 0/12 |
| top8 | gate-alias | 33.34 | 161.9 | 0.00 | 0 | 0/12 |
| top8 | v45 | 37.38 | 177.8 | 0.00 | 0 | 0/12 |
| phrases8 | DuckDB | 37.13 | 237.1 | 0.00 | 0 | 0/12 |
| phrases8 | gate-alias | 28.32 | 150.0 | 0.00 | 0 | 0/12 |
| phrases8 | v45 | 30.78 | 159.0 | 0.00 | 0 | 0/12 |

[arena46b](arena46b-stats.csv)
