### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 65.46 | 274.0 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | probe-four | 30.57 | 146.6 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | keys-cache | 30.73 | 146.0 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | v45 | 31.46 | 160.7 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | DuckDB | 41.09 | 166.7 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | probe-four | 14.47 | 65.0 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | keys-cache | 14.18 | 63.6 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | v45 | 14.94 | 67.7 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | DuckDB | 494.72 | 3793.5 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | probe-four | 289.71 | 2084.7 | 0.00 | 0 | 3/8 |
| Q6 distinct phrases | keys-cache | 285.68 | 2035.5 | 0.00 | 0 | 2/8 |
| Q6 distinct phrases | v45 | 326.22 | 2339.3 | 0.00 | 0 | 3/8 |
| Q13 phrase ranking | DuckDB | 432.70 | 3222.7 | 0.00 | 0 | 0/8 |
| Q13 phrase ranking | probe-four | 311.67 | 2070.8 | 0.00 | 0 | 1/8 |
| Q13 phrase ranking | keys-cache | 293.96 | 1954.6 | 0.00 | 0 | 3/8 |
| Q13 phrase ranking | v45 | 321.39 | 2082.3 | 0.00 | 0 | 2/8 |
| report-Q14-100 | DuckDB | 871.79 | 6700.8 | 0.66 | 0 | 6/8 |
| report-Q14-100 | probe-four | 506.57 | 3429.6 | 0.00 | 0 | 2/8 |
| report-Q14-100 | keys-cache | 526.81 | 3649.4 | 0.00 | 0 | 0/8 |
| report-Q14-100 | v45 | 459.23 | 3125.3 | 0.00 | 0 | 1/8 |
| report-Q15-100 | DuckDB | 578.18 | 4437.8 | 0.00 | 0 | 0/8 |
| report-Q15-100 | probe-four | 445.84 | 3058.0 | 0.00 | 0 | 0/8 |
| report-Q15-100 | keys-cache | 520.59 | 3658.2 | 0.00 | 0 | 0/8 |
| report-Q15-100 | v45 | 497.75 | 3466.7 | 0.00 | 0 | 0/8 |
| top8 | DuckDB | 41.37 | 268.5 | 0.00 | 0 | 0/8 |
| top8 | probe-four | 38.20 | 173.2 | 0.00 | 0 | 0/8 |
| top8 | keys-cache | 42.14 | 211.0 | 0.00 | 0 | 0/8 |
| top8 | v45 | 36.71 | 176.5 | 0.00 | 0 | 0/8 |
| phrases8 | DuckDB | 40.25 | 250.1 | 0.00 | 0 | 0/8 |
| phrases8 | probe-four | 32.55 | 167.7 | 0.00 | 0 | 0/8 |
| phrases8 | keys-cache | 31.27 | 165.9 | 0.00 | 0 | 0/8 |
| phrases8 | v45 | 34.66 | 174.7 | 0.00 | 0 | 0/8 |
| report-Q14-8 | DuckDB | 74.48 | 496.4 | 0.00 | 0 | 0/8 |
| report-Q14-8 | probe-four | 55.82 | 296.0 | 0.00 | 0 | 0/8 |
| report-Q14-8 | keys-cache | 54.05 | 266.3 | 0.00 | 0 | 0/8 |
| report-Q14-8 | v45 | 51.66 | 261.3 | 0.00 | 0 | 0/8 |
| report-Q15-8 | DuckDB | 58.41 | 390.7 | 0.00 | 0 | 0/8 |
| report-Q15-8 | probe-four | 56.46 | 295.8 | 0.00 | 0 | 0/8 |
| report-Q15-8 | keys-cache | 57.83 | 323.7 | 0.00 | 0 | 0/8 |
| report-Q15-8 | v45 | 56.18 | 276.8 | 0.00 | 0 | 0/8 |
| composite-hot | DuckDB | 7.58 | 39.8 | 0.00 | 0 | 0/8 |
| composite-hot | probe-four | 5.66 | 38.0 | 0.00 | 0 | 0/8 |
| composite-hot | keys-cache | 6.74 | 40.7 | 0.00 | 0 | 0/8 |
| composite-hot | v45 | 6.05 | 39.9 | 0.00 | 0 | 0/8 |
| composite-one | DuckDB | 21.10 | 133.0 | 0.00 | 0 | 0/8 |
| composite-one | probe-four | 22.83 | 141.4 | 0.00 | 0 | 0/8 |
| composite-one | keys-cache | 21.18 | 138.6 | 0.00 | 0 | 0/8 |
| composite-one | v45 | 23.63 | 145.3 | 0.00 | 0 | 0/8 |
| composite-wide | DuckDB | 16.72 | 110.4 | 0.00 | 0 | 0/8 |
| composite-wide | probe-four | 28.93 | 167.0 | 0.00 | 0 | 0/8 |
| composite-wide | keys-cache | 35.85 | 208.7 | 0.00 | 0 | 0/8 |
| composite-wide | v45 | 28.95 | 165.9 | 0.00 | 0 | 0/8 |
| many-sparse-SNAPPY-group | DuckDB | 16.86 | 105.6 | 0.00 | 0 | 0/8 |
| many-sparse-SNAPPY-group | probe-four | 19.17 | 117.1 | 0.00 | 0 | 0/8 |
| many-sparse-SNAPPY-group | keys-cache | 17.98 | 113.1 | 0.00 | 0 | 0/8 |
| many-sparse-SNAPPY-group | v45 | 18.36 | 115.1 | 0.00 | 0 | 0/8 |
| many-dense-SNAPPY-group | DuckDB | 54.22 | 375.8 | 0.00 | 0 | 0/8 |
| many-dense-SNAPPY-group | probe-four | 99.55 | 691.8 | 0.00 | 0 | 0/8 |
| many-dense-SNAPPY-group | keys-cache | 75.82 | 520.8 | 0.00 | 0 | 0/8 |
| many-dense-SNAPPY-group | v45 | 85.11 | 593.1 | 0.00 | 0 | 0/8 |
| self-many-exact | DuckDB | 43.52 | 302.4 | 0.00 | 0 | 0/8 |
| self-many-exact | probe-four | 37.91 | 255.6 | 0.00 | 0 | 0/8 |
| self-many-exact | keys-cache | 37.32 | 261.1 | 0.00 | 0 | 0/8 |
| self-many-exact | v45 | 43.35 | 294.9 | 0.00 | 0 | 0/8 |
| self-many-group | DuckDB | 42.33 | 295.4 | 0.00 | 0 | 0/8 |
| self-many-group | probe-four | 44.64 | 299.2 | 0.00 | 0 | 0/8 |
| self-many-group | keys-cache | 47.75 | 332.0 | 0.00 | 0 | 0/8 |
| self-many-group | v45 | 45.29 | 308.1 | 0.00 | 0 | 0/8 |
| self-dict-group | DuckDB | 5.69 | 29.6 | 0.00 | 0 | 0/8 |
| self-dict-group | probe-four | 3.76 | 23.5 | 0.00 | 0 | 0/8 |
| self-dict-group | keys-cache | 4.02 | 26.1 | 0.00 | 0 | 0/8 |
| self-dict-group | v45 | 3.64 | 23.7 | 0.00 | 0 | 0/8 |
| self-hot-group | DuckDB | 22.17 | 132.7 | 0.00 | 0 | 0/8 |
| self-hot-group | probe-four | 15.53 | 106.7 | 0.00 | 0 | 0/8 |
| self-hot-group | keys-cache | 13.63 | 95.2 | 0.00 | 0 | 0/8 |
| self-hot-group | v45 | 13.85 | 93.0 | 0.00 | 0 | 0/8 |
| self-spread-group | DuckDB | 18.37 | 113.7 | 0.00 | 0 | 0/8 |
| self-spread-group | probe-four | 12.56 | 86.3 | 0.00 | 0 | 0/8 |
| self-spread-group | keys-cache | 11.72 | 79.1 | 0.00 | 0 | 0/8 |
| self-spread-group | v45 | 12.54 | 86.1 | 0.00 | 0 | 0/8 |
| exact-Referer-8 | DuckDB | 145.08 | 1002.0 | 0.00 | 0 | 0/8 |
| exact-Referer-8 | probe-four | 127.11 | 714.2 | 0.00 | 0 | 0/8 |
| exact-Referer-8 | keys-cache | 142.76 | 815.7 | 0.00 | 0 | 0/8 |
| exact-Referer-8 | v45 | 130.75 | 756.4 | 0.00 | 0 | 0/8 |
| exact-URL-8 | DuckDB | 160.22 | 1114.1 | 0.00 | 0 | 0/8 |
| exact-URL-8 | probe-four | 127.40 | 749.5 | 0.00 | 0 | 0/8 |
| exact-URL-8 | keys-cache | 120.24 | 705.6 | 0.00 | 0 | 0/8 |
| exact-URL-8 | v45 | 121.74 | 702.1 | 0.00 | 0 | 0/8 |

[probes46b](probes46b-stats.csv)
