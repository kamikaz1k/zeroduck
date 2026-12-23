### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 59.36 | 224.8 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | rank-head | 28.16 | 131.6 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | v47 | 27.33 | 131.8 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | DuckDB | 38.01 | 166.0 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | rank-head | 15.81 | 72.0 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v47 | 16.39 | 74.5 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | DuckDB | 372.11 | 2839.8 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | rank-head | 247.61 | 1803.6 | 0.00 | 0 | 2/12 |
| Q6 distinct phrases | v47 | 248.72 | 1785.2 | 0.00 | 0 | 1/12 |
| Q13 phrase ranking | DuckDB | 426.20 | 3231.4 | 0.00 | 0 | 1/12 |
| Q13 phrase ranking | rank-head | 285.22 | 2056.9 | 0.00 | 0 | 1/12 |
| Q13 phrase ranking | v47 | 296.09 | 2112.8 | 0.00 | 0 | 1/12 |
| top8 | DuckDB | 40.52 | 263.8 | 0.00 | 0 | 0/12 |
| top8 | rank-head | 33.34 | 166.5 | 0.00 | 0 | 0/12 |
| top8 | v47 | 34.12 | 174.1 | 0.00 | 0 | 0/12 |
| self-hot-group | DuckDB | 19.14 | 123.6 | 0.00 | 0 | 0/12 |
| self-hot-group | rank-head | 14.29 | 98.7 | 0.00 | 0 | 0/12 |
| self-hot-group | v47 | 13.35 | 93.3 | 0.00 | 0 | 0/12 |
| self-dict-group | DuckDB | 6.32 | 31.6 | 0.00 | 0 | 0/12 |
| self-dict-group | rank-head | 4.22 | 27.4 | 0.00 | 0 | 0/12 |
| self-dict-group | v47 | 4.28 | 27.8 | 0.00 | 0 | 0/12 |
| self-spread-group | DuckDB | 19.85 | 129.5 | 0.00 | 0 | 0/12 |
| self-spread-group | rank-head | 13.01 | 87.3 | 0.00 | 0 | 0/12 |
| self-spread-group | v47 | 13.80 | 94.2 | 0.00 | 0 | 0/12 |
| self-many-group | DuckDB | 51.24 | 350.6 | 0.00 | 0 | 0/12 |
| self-many-group | rank-head | 56.33 | 383.7 | 0.00 | 0 | 0/12 |
| self-many-group | v47 | 61.17 | 414.5 | 0.00 | 0 | 0/12 |
| equal-none-border-group | DuckDB | 5.35 | 22.4 | 0.00 | 0 | 0/12 |
| equal-none-border-group | rank-head | 5.93 | 38.3 | 0.00 | 0 | 0/12 |
| equal-none-border-group | v47 | 6.12 | 39.4 | 0.00 | 0 | 0/12 |
| equal-snappy-medium-group | DuckDB | 6.45 | 27.4 | 0.00 | 0 | 0/12 |
| equal-snappy-medium-group | rank-head | 6.64 | 43.4 | 0.00 | 0 | 0/12 |
| equal-snappy-medium-group | v47 | 6.80 | 42.7 | 0.00 | 0 | 0/12 |
| equal-none-longer-group | DuckDB | 13.96 | 71.5 | 0.00 | 0 | 0/12 |
| equal-none-longer-group | rank-head | 9.36 | 56.4 | 0.00 | 0 | 0/12 |
| equal-none-longer-group | v47 | 10.22 | 62.2 | 0.00 | 0 | 0/12 |
| short-be16-group | DuckDB | 4.37 | 17.8 | 0.00 | 0 | 0/12 |
| short-be16-group | rank-head | 5.65 | 35.0 | 0.00 | 0 | 0/12 |
| short-be16-group | v47 | 5.88 | 35.4 | 0.00 | 0 | 0/12 |
| short-collisions-group | DuckDB | 3.25 | 11.3 | 0.00 | 0 | 0/12 |
| short-collisions-group | rank-head | 3.78 | 24.9 | 0.00 | 0 | 0/12 |
| short-collisions-group | v47 | 3.73 | 24.8 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | DuckDB | 47.67 | 320.6 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | rank-head | 86.50 | 602.7 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | v47 | 87.24 | 601.9 | 0.00 | 0 | 0/12 |
| URL-sparse-SNAPPY-group | DuckDB | 39.76 | 251.6 | 0.00 | 0 | 0/12 |
| URL-sparse-SNAPPY-group | rank-head | 32.06 | 207.3 | 0.00 | 0 | 0/12 |
| URL-sparse-SNAPPY-group | v47 | 30.06 | 200.4 | 0.00 | 0 | 0/12 |
| Title-dense-SNAPPY-group | DuckDB | 109.53 | 728.0 | 0.00 | 0 | 0/12 |
| Title-dense-SNAPPY-group | rank-head | 94.38 | 673.3 | 0.00 | 0 | 0/12 |
| Title-dense-SNAPPY-group | v47 | 84.44 | 585.9 | 0.00 | 0 | 0/12 |
| large-17-group | DuckDB | 226.58 | 1723.6 | 0.00 | 0 | 0/12 |
| large-17-group | rank-head | 379.66 | 2770.5 | 0.00 | 0 | 0/12 |
| large-17-group | v47 | 406.88 | 2946.0 | 0.00 | 0 | 0/12 |
| report-Q14-100 | DuckDB | 837.50 | 6501.8 | 0.57 | 0 | 9/12 |
| report-Q14-100 | rank-head | 380.08 | 2719.3 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v47 | 420.89 | 2999.0 | 0.00 | 0 | 0/12 |
| report-Q15-100 | DuckDB | 645.29 | 4934.2 | 0.00 | 0 | 0/12 |
| report-Q15-100 | rank-head | 398.05 | 2842.3 | 0.00 | 0 | 0/12 |
| report-Q15-100 | v47 | 380.44 | 2743.3 | 0.00 | 0 | 0/12 |
| report-Q9-8 | DuckDB | 32.48 | 197.4 | 0.00 | 0 | 0/12 |
| report-Q9-8 | rank-head | 26.12 | 128.3 | 0.00 | 0 | 0/12 |
| report-Q9-8 | v47 | 26.26 | 132.0 | 0.00 | 0 | 0/12 |
| exact-URL-8 | DuckDB | 154.28 | 1051.5 | 0.00 | 0 | 0/12 |
| exact-URL-8 | rank-head | 112.12 | 679.8 | 0.00 | 0 | 0/12 |
| exact-URL-8 | v47 | 112.63 | 676.7 | 0.00 | 0 | 0/12 |
| users8 | DuckDB | 22.38 | 139.5 | 0.00 | 0 | 0/12 |
| users8 | rank-head | 8.87 | 49.6 | 0.00 | 0 | 0/12 |
| users8 | v47 | 9.64 | 51.7 | 0.00 | 0 | 0/12 |

[head48-a](head48-a-stats.csv)
