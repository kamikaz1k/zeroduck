### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 58.39 | 221.6 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | page-match | 26.37 | 120.0 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | page-order | 26.05 | 119.0 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | DuckDB | 32.16 | 135.1 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | page-match | 12.62 | 57.5 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | page-order | 12.73 | 57.5 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | DuckDB | 367.56 | 2816.2 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | page-match | 240.29 | 1731.1 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | page-order | 246.64 | 1779.9 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | DuckDB | 510.19 | 3951.4 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | page-match | 311.45 | 2246.8 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | page-order | 280.17 | 2009.3 | 0.00 | 0 | 0/6 |
| mix-long | DuckDB | 16.32 | 97.7 | 0.00 | 0 | 0/6 |
| mix-long | page-match | 19.45 | 105.4 | 0.00 | 0 | 0/6 |
| mix-long | page-order | 17.33 | 103.0 | 0.00 | 0 | 0/6 |
| short-collisions-exact | DuckDB | 3.28 | 12.3 | 0.00 | 0 | 0/6 |
| short-collisions-exact | page-match | 2.98 | 17.1 | 0.00 | 0 | 0/6 |
| short-collisions-exact | page-order | 2.95 | 16.1 | 0.00 | 0 | 0/6 |
| short-variable-group | DuckDB | 8.20 | 35.0 | 0.00 | 0 | 0/6 |
| short-variable-group | page-match | 8.42 | 50.1 | 0.00 | 0 | 0/6 |
| short-variable-group | page-order | 8.37 | 51.7 | 0.00 | 0 | 0/6 |
| self-spread-group | DuckDB | 19.19 | 122.1 | 0.00 | 0 | 0/6 |
| self-spread-group | page-match | 12.99 | 84.1 | 0.00 | 0 | 0/6 |
| self-spread-group | page-order | 12.27 | 83.0 | 0.00 | 0 | 0/6 |
| self-many-group | DuckDB | 46.98 | 328.9 | 0.00 | 0 | 0/6 |
| self-many-group | page-match | 53.87 | 377.7 | 0.00 | 0 | 0/6 |
| self-many-group | page-order | 52.34 | 349.4 | 0.00 | 0 | 0/6 |
| self-hot-group | DuckDB | 32.63 | 208.3 | 0.00 | 0 | 0/6 |
| self-hot-group | page-match | 17.87 | 118.7 | 0.00 | 0 | 0/6 |
| self-hot-group | page-order | 19.37 | 132.7 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | DuckDB | 148.73 | 1036.1 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | page-match | 118.76 | 678.1 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | page-order | 115.31 | 646.2 | 0.00 | 0 | 0/6 |
| exact-Title-8 | DuckDB | 164.07 | 1112.3 | 0.00 | 0 | 0/6 |
| exact-Title-8 | page-match | 111.86 | 698.4 | 0.00 | 0 | 0/6 |
| exact-Title-8 | page-order | 117.05 | 710.5 | 0.00 | 0 | 0/6 |
| exact-URL-8 | DuckDB | 137.61 | 968.4 | 0.00 | 0 | 0/6 |
| exact-URL-8 | page-match | 109.18 | 645.6 | 0.00 | 0 | 0/6 |
| exact-URL-8 | page-order | 105.65 | 632.7 | 0.00 | 0 | 0/6 |
| report-Q15-100 | DuckDB | 589.96 | 4552.4 | 0.00 | 0 | 0/6 |
| report-Q15-100 | page-match | 381.15 | 2848.5 | 0.00 | 0 | 0/6 |
| report-Q15-100 | page-order | 401.60 | 2979.3 | 0.00 | 0 | 1/6 |
| report-Q14-100 | DuckDB | 916.39 | 7079.1 | 1.48 | 0 | 4/6 |
| report-Q14-100 | page-match | 455.26 | 3334.7 | 0.00 | 0 | 0/6 |
| report-Q14-100 | page-order | 571.70 | 4163.4 | 0.00 | 0 | 0/6 |

[equal47-b](equal47-b-stats.csv)
