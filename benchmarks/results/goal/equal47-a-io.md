### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 54.52 | 209.4 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | page-match | 27.21 | 125.8 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | page-order | 26.35 | 119.6 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | DuckDB | 33.83 | 135.2 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | page-match | 12.80 | 57.3 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | page-order | 13.11 | 57.8 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | DuckDB | 427.35 | 3299.9 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | page-match | 253.61 | 1827.5 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | page-order | 283.82 | 2070.8 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | DuckDB | 381.07 | 2941.4 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | page-match | 256.54 | 1897.8 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | page-order | 271.03 | 1977.0 | 0.00 | 0 | 0/6 |
| report-Q14-100 | DuckDB | 862.14 | 6674.9 | 0.00 | 0 | 2/6 |
| report-Q14-100 | page-match | 419.35 | 3032.1 | 0.00 | 0 | 0/6 |
| report-Q14-100 | page-order | 415.83 | 3046.4 | 0.00 | 0 | 0/6 |
| report-Q15-100 | DuckDB | 745.64 | 5763.5 | 0.00 | 0 | 0/6 |
| report-Q15-100 | page-match | 431.58 | 3208.1 | 0.00 | 0 | 0/6 |
| report-Q15-100 | page-order | 437.24 | 3176.8 | 0.00 | 0 | 0/6 |
| exact-URL-8 | DuckDB | 133.09 | 925.5 | 0.00 | 0 | 0/6 |
| exact-URL-8 | page-match | 105.79 | 628.1 | 0.00 | 0 | 0/6 |
| exact-URL-8 | page-order | 109.14 | 645.4 | 0.00 | 0 | 0/6 |
| exact-Title-8 | DuckDB | 227.13 | 1561.7 | 0.00 | 0 | 0/6 |
| exact-Title-8 | page-match | 135.44 | 806.4 | 0.00 | 0 | 0/6 |
| exact-Title-8 | page-order | 156.11 | 984.9 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | DuckDB | 157.47 | 1108.6 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | page-match | 110.58 | 658.0 | 0.00 | 0 | 1/6 |
| exact-Referer-8 | page-order | 113.80 | 645.1 | 0.00 | 0 | 0/6 |
| self-hot-group | DuckDB | 19.04 | 121.9 | 0.00 | 0 | 0/6 |
| self-hot-group | page-match | 13.13 | 92.0 | 0.00 | 0 | 0/6 |
| self-hot-group | page-order | 13.20 | 92.8 | 0.00 | 0 | 0/6 |
| self-many-group | DuckDB | 55.22 | 377.9 | 0.00 | 0 | 0/6 |
| self-many-group | page-match | 45.46 | 316.3 | 0.00 | 0 | 0/6 |
| self-many-group | page-order | 46.91 | 325.3 | 0.00 | 0 | 0/6 |
| self-spread-group | DuckDB | 27.81 | 171.9 | 0.00 | 0 | 0/6 |
| self-spread-group | page-match | 15.34 | 105.1 | 0.00 | 0 | 0/6 |
| self-spread-group | page-order | 20.68 | 123.1 | 0.00 | 0 | 0/6 |
| short-variable-group | DuckDB | 6.64 | 28.0 | 0.00 | 0 | 0/6 |
| short-variable-group | page-match | 5.64 | 32.5 | 0.00 | 0 | 0/6 |
| short-variable-group | page-order | 5.89 | 35.2 | 0.00 | 0 | 0/6 |
| short-collisions-exact | DuckDB | 3.39 | 12.5 | 0.00 | 0 | 0/6 |
| short-collisions-exact | page-match | 3.68 | 17.7 | 0.00 | 0 | 0/6 |
| short-collisions-exact | page-order | 3.04 | 16.2 | 0.00 | 0 | 0/6 |
| mix-long | DuckDB | 18.64 | 116.8 | 0.00 | 0 | 0/6 |
| mix-long | page-match | 18.66 | 112.5 | 0.00 | 0 | 0/6 |
| mix-long | page-order | 19.18 | 117.2 | 0.00 | 0 | 0/6 |

[equal47-a](equal47-a-stats.csv)
