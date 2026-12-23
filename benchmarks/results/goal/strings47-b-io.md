### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | v47 | 28.69 | 136.8 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | DuckDB | 58.73 | 236.5 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | compare-lines | 27.66 | 126.8 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | page-compared | 29.15 | 135.1 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v47 | 13.34 | 60.3 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | DuckDB | 34.18 | 147.6 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | compare-lines | 12.89 | 59.3 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | page-compared | 12.88 | 59.2 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | v47 | 257.05 | 1853.7 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | DuckDB | 396.72 | 3028.2 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | compare-lines | 244.81 | 1760.7 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | page-compared | 247.31 | 1770.3 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | v47 | 286.24 | 2050.7 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | DuckDB | 427.53 | 3284.1 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | compare-lines | 279.73 | 2035.1 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | page-compared | 261.23 | 1913.7 | 0.00 | 0 | 0/12 |
| equal-snappy-small-group | v47 | 5.00 | 32.6 | 0.00 | 0 | 0/12 |
| equal-snappy-small-group | DuckDB | 4.46 | 19.1 | 0.00 | 0 | 0/12 |
| equal-snappy-small-group | compare-lines | 5.32 | 33.2 | 0.00 | 0 | 0/12 |
| equal-snappy-small-group | page-compared | 5.11 | 32.7 | 0.00 | 0 | 0/12 |
| equal-snappy-border-group | v47 | 6.13 | 38.6 | 0.00 | 0 | 0/12 |
| equal-snappy-border-group | DuckDB | 4.73 | 20.9 | 0.00 | 0 | 0/12 |
| equal-snappy-border-group | compare-lines | 5.86 | 38.0 | 0.00 | 0 | 0/12 |
| equal-snappy-border-group | page-compared | 6.00 | 39.4 | 0.00 | 0 | 0/12 |
| equal-snappy-medium-group | v47 | 6.72 | 43.2 | 0.00 | 0 | 0/12 |
| equal-snappy-medium-group | DuckDB | 5.64 | 26.6 | 0.00 | 0 | 0/12 |
| equal-snappy-medium-group | compare-lines | 6.55 | 42.9 | 0.00 | 0 | 0/12 |
| equal-snappy-medium-group | page-compared | 6.64 | 43.1 | 0.00 | 0 | 0/12 |
| equal-snappy-longer-group | v47 | 9.37 | 58.7 | 0.00 | 0 | 0/12 |
| equal-snappy-longer-group | DuckDB | 11.88 | 63.1 | 0.00 | 0 | 0/12 |
| equal-snappy-longer-group | compare-lines | 9.66 | 57.5 | 0.00 | 0 | 0/12 |
| equal-snappy-longer-group | page-compared | 9.66 | 58.7 | 0.00 | 0 | 0/12 |
| equal-none-longer-exact | v47 | 7.82 | 45.3 | 0.00 | 0 | 0/12 |
| equal-none-longer-exact | DuckDB | 11.32 | 59.8 | 0.00 | 0 | 0/12 |
| equal-none-longer-exact | compare-lines | 7.77 | 43.3 | 0.00 | 0 | 0/12 |
| equal-none-longer-exact | page-compared | 7.26 | 42.1 | 0.00 | 0 | 0/12 |
| equal-none-medium-exact | v47 | 6.00 | 35.8 | 0.00 | 0 | 0/12 |
| equal-none-medium-exact | DuckDB | 8.00 | 36.5 | 0.00 | 0 | 0/12 |
| equal-none-medium-exact | compare-lines | 6.69 | 35.2 | 0.00 | 0 | 0/12 |
| equal-none-medium-exact | page-compared | 6.47 | 32.2 | 0.00 | 0 | 0/12 |
| equal-none-border-exact | v47 | 4.62 | 25.4 | 0.00 | 0 | 0/12 |
| equal-none-border-exact | DuckDB | 6.79 | 31.6 | 0.00 | 0 | 0/12 |
| equal-none-border-exact | compare-lines | 4.99 | 24.2 | 0.00 | 0 | 0/12 |
| equal-none-border-exact | page-compared | 5.00 | 26.2 | 0.00 | 0 | 0/12 |
| equal-none-small-exact | v47 | 4.03 | 22.4 | 0.00 | 0 | 0/12 |
| equal-none-small-exact | DuckDB | 4.33 | 18.6 | 0.00 | 0 | 0/12 |
| equal-none-small-exact | compare-lines | 3.97 | 22.2 | 0.00 | 0 | 0/12 |
| equal-none-small-exact | page-compared | 4.07 | 22.2 | 0.00 | 0 | 0/12 |
| short-collisions-exact | v47 | 4.14 | 16.8 | 0.00 | 0 | 0/12 |
| short-collisions-exact | DuckDB | 3.79 | 13.3 | 0.00 | 0 | 0/12 |
| short-collisions-exact | compare-lines | 4.65 | 21.1 | 0.00 | 0 | 0/12 |
| short-collisions-exact | page-compared | 4.60 | 18.7 | 0.00 | 0 | 0/12 |
| short-be16-group | v47 | 6.17 | 38.7 | 0.00 | 0 | 0/12 |
| short-be16-group | DuckDB | 4.81 | 18.8 | 0.00 | 0 | 0/12 |
| short-be16-group | compare-lines | 6.47 | 37.4 | 0.00 | 0 | 0/12 |
| short-be16-group | page-compared | 6.07 | 35.7 | 0.00 | 0 | 0/12 |
| short-be2-group | v47 | 3.31 | 16.1 | 0.00 | 0 | 0/12 |
| short-be2-group | DuckDB | 6.05 | 26.2 | 0.00 | 0 | 0/12 |
| short-be2-group | compare-lines | 3.14 | 15.5 | 0.00 | 0 | 0/12 |
| short-be2-group | page-compared | 3.29 | 16.9 | 0.00 | 0 | 0/12 |
| short-variable-exact | v47 | 4.27 | 23.5 | 0.00 | 0 | 0/12 |
| short-variable-exact | DuckDB | 4.64 | 19.3 | 0.00 | 0 | 0/12 |
| short-variable-exact | compare-lines | 3.96 | 23.1 | 0.00 | 0 | 0/12 |
| short-variable-exact | page-compared | 4.35 | 23.5 | 0.00 | 0 | 0/12 |
| self-spread-group | v47 | 12.00 | 80.7 | 0.00 | 0 | 0/12 |
| self-spread-group | DuckDB | 18.78 | 115.9 | 0.00 | 0 | 0/12 |
| self-spread-group | compare-lines | 12.11 | 81.7 | 0.00 | 0 | 0/12 |
| self-spread-group | page-compared | 12.14 | 81.4 | 0.00 | 0 | 0/12 |
| self-dict-group | v47 | 4.17 | 26.5 | 0.00 | 0 | 0/12 |
| self-dict-group | DuckDB | 6.28 | 31.1 | 0.00 | 0 | 0/12 |
| self-dict-group | compare-lines | 4.01 | 25.3 | 0.00 | 0 | 0/12 |
| self-dict-group | page-compared | 3.98 | 25.7 | 0.00 | 0 | 0/12 |
| self-hot-group | v47 | 13.19 | 92.9 | 0.00 | 0 | 0/12 |
| self-hot-group | DuckDB | 19.15 | 119.2 | 0.00 | 0 | 0/12 |
| self-hot-group | compare-lines | 13.57 | 95.0 | 0.00 | 0 | 0/12 |
| self-hot-group | page-compared | 13.29 | 93.1 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | v47 | 77.70 | 548.5 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | DuckDB | 45.44 | 312.0 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | compare-lines | 80.26 | 568.3 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | page-compared | 81.21 | 554.5 | 0.00 | 0 | 0/12 |
| exact-MobilePhoneModel-8 | v47 | 1.38 | 5.8 | 0.00 | 0 | 0/12 |
| exact-MobilePhoneModel-8 | DuckDB | 5.58 | 25.0 | 0.00 | 0 | 0/12 |
| exact-MobilePhoneModel-8 | compare-lines | 1.37 | 5.7 | 0.00 | 0 | 0/12 |
| exact-MobilePhoneModel-8 | page-compared | 1.45 | 5.7 | 0.00 | 0 | 0/12 |
| mix-long | v47 | 16.90 | 101.4 | 0.00 | 0 | 0/12 |
| mix-long | DuckDB | 16.88 | 99.6 | 0.00 | 0 | 0/12 |
| mix-long | compare-lines | 18.00 | 106.9 | 0.00 | 0 | 0/12 |
| mix-long | page-compared | 16.46 | 98.0 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | v47 | 109.10 | 658.0 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | DuckDB | 149.62 | 1057.6 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | compare-lines | 113.81 | 674.4 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | page-compared | 113.31 | 662.9 | 0.00 | 0 | 0/12 |
| exact-URL-8 | v47 | 111.77 | 661.0 | 0.00 | 0 | 0/12 |
| exact-URL-8 | DuckDB | 149.64 | 1041.6 | 0.00 | 0 | 0/12 |
| exact-URL-8 | compare-lines | 107.56 | 641.5 | 0.00 | 0 | 0/12 |
| exact-URL-8 | page-compared | 111.05 | 629.1 | 0.00 | 0 | 0/12 |
| exact-Title-8 | v47 | 129.90 | 789.4 | 0.00 | 0 | 0/12 |
| exact-Title-8 | DuckDB | 192.02 | 1290.1 | 0.00 | 0 | 0/12 |
| exact-Title-8 | compare-lines | 126.27 | 739.9 | 0.00 | 0 | 0/12 |
| exact-Title-8 | page-compared | 144.56 | 843.7 | 0.00 | 0 | 0/12 |
| report-Q15-100 | v47 | 382.77 | 2815.4 | 0.00 | 0 | 0/12 |
| report-Q15-100 | DuckDB | 616.45 | 4750.6 | 0.00 | 0 | 0/12 |
| report-Q15-100 | compare-lines | 364.05 | 2660.0 | 0.00 | 0 | 0/12 |
| report-Q15-100 | page-compared | 360.06 | 2643.4 | 0.00 | 0 | 1/12 |
| report-Q14-100 | v47 | 376.31 | 2689.5 | 0.00 | 0 | 1/12 |
| report-Q14-100 | DuckDB | 933.47 | 7177.9 | 3.41 | 0 | 8/12 |
| report-Q14-100 | compare-lines | 395.73 | 2851.1 | 0.00 | 0 | 1/12 |
| report-Q14-100 | page-compared | 407.67 | 2922.8 | 0.00 | 0 | 2/12 |

[strings47-b](strings47-b-stats.csv)
