### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | v47 | 28.40 | 135.3 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | DuckDB | 61.29 | 252.5 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | page-compared | 28.45 | 130.9 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | compare-lines | 28.41 | 129.2 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | v47 | 13.27 | 59.0 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | DuckDB | 34.18 | 143.8 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | page-compared | 13.02 | 59.4 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | compare-lines | 13.04 | 59.2 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | v47 | 259.43 | 1872.1 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | DuckDB | 396.72 | 3028.2 | 0.00 | 0 | 1/24 |
| Q6 distinct phrases | page-compared | 257.51 | 1863.5 | 0.00 | 0 | 1/24 |
| Q6 distinct phrases | compare-lines | 252.32 | 1836.4 | 0.00 | 0 | 2/24 |
| Q13 phrase ranking | v47 | 274.98 | 2017.7 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | DuckDB | 440.67 | 3331.4 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | page-compared | 262.67 | 1911.7 | 0.00 | 0 | 1/24 |
| Q13 phrase ranking | compare-lines | 257.67 | 1885.7 | 0.00 | 0 | 0/24 |
| report-Q14-100 | v47 | 399.23 | 2913.8 | 0.00 | 0 | 3/24 |
| report-Q14-100 | DuckDB | 957.57 | 7452.0 | 6.12 | 0 | 20/24 |
| report-Q14-100 | page-compared | 407.89 | 2947.6 | 0.00 | 0 | 4/24 |
| report-Q14-100 | compare-lines | 418.72 | 2947.4 | 0.00 | 0 | 3/24 |
| report-Q15-100 | v47 | 386.95 | 2848.7 | 0.00 | 0 | 0/24 |
| report-Q15-100 | DuckDB | 626.91 | 4757.6 | 0.00 | 0 | 0/24 |
| report-Q15-100 | page-compared | 363.95 | 2654.4 | 0.00 | 0 | 1/24 |
| report-Q15-100 | compare-lines | 362.97 | 2647.0 | 0.00 | 0 | 0/24 |
| exact-Title-8 | v47 | 131.99 | 813.7 | 0.00 | 0 | 0/24 |
| exact-Title-8 | DuckDB | 190.39 | 1270.1 | 0.00 | 0 | 0/24 |
| exact-Title-8 | page-compared | 137.52 | 785.4 | 0.00 | 0 | 0/24 |
| exact-Title-8 | compare-lines | 123.42 | 757.1 | 0.00 | 0 | 0/24 |
| exact-URL-8 | v47 | 112.66 | 683.7 | 0.00 | 0 | 0/24 |
| exact-URL-8 | DuckDB | 159.17 | 1084.6 | 0.00 | 0 | 0/24 |
| exact-URL-8 | page-compared | 117.55 | 701.2 | 0.00 | 0 | 0/24 |
| exact-URL-8 | compare-lines | 107.56 | 645.8 | 0.00 | 0 | 0/24 |
| exact-Referer-8 | v47 | 111.22 | 660.1 | 0.00 | 0 | 1/24 |
| exact-Referer-8 | DuckDB | 157.70 | 1093.3 | 0.00 | 0 | 0/24 |
| exact-Referer-8 | page-compared | 123.85 | 707.6 | 0.00 | 0 | 0/24 |
| exact-Referer-8 | compare-lines | 123.98 | 730.3 | 0.00 | 0 | 1/24 |
| mix-long | v47 | 17.39 | 104.5 | 0.00 | 0 | 0/24 |
| mix-long | DuckDB | 17.59 | 109.4 | 0.00 | 0 | 0/24 |
| mix-long | page-compared | 16.89 | 100.8 | 0.00 | 0 | 0/24 |
| mix-long | compare-lines | 17.59 | 105.6 | 0.00 | 0 | 0/24 |
| exact-MobilePhoneModel-8 | v47 | 1.33 | 5.6 | 0.00 | 0 | 0/24 |
| exact-MobilePhoneModel-8 | DuckDB | 5.54 | 25.0 | 0.00 | 0 | 0/24 |
| exact-MobilePhoneModel-8 | page-compared | 1.37 | 5.6 | 0.00 | 0 | 0/24 |
| exact-MobilePhoneModel-8 | compare-lines | 1.33 | 5.6 | 0.00 | 0 | 0/24 |
| many-dense-SNAPPY-group | v47 | 85.57 | 587.9 | 0.00 | 0 | 0/24 |
| many-dense-SNAPPY-group | DuckDB | 50.08 | 342.3 | 0.00 | 0 | 0/24 |
| many-dense-SNAPPY-group | page-compared | 84.67 | 583.9 | 0.00 | 0 | 0/24 |
| many-dense-SNAPPY-group | compare-lines | 86.33 | 610.4 | 0.00 | 0 | 0/24 |
| self-hot-group | v47 | 13.87 | 95.8 | 0.00 | 0 | 0/24 |
| self-hot-group | DuckDB | 20.02 | 126.4 | 0.00 | 0 | 0/24 |
| self-hot-group | page-compared | 13.54 | 93.7 | 0.00 | 0 | 0/24 |
| self-hot-group | compare-lines | 13.71 | 95.7 | 0.00 | 0 | 0/24 |
| self-dict-group | v47 | 4.38 | 28.0 | 0.00 | 0 | 0/24 |
| self-dict-group | DuckDB | 6.82 | 35.6 | 0.00 | 0 | 0/24 |
| self-dict-group | page-compared | 4.48 | 28.0 | 0.00 | 0 | 0/24 |
| self-dict-group | compare-lines | 4.40 | 26.8 | 0.00 | 0 | 0/24 |
| self-spread-group | v47 | 13.10 | 87.7 | 0.00 | 0 | 0/24 |
| self-spread-group | DuckDB | 20.28 | 124.1 | 0.00 | 0 | 0/24 |
| self-spread-group | page-compared | 13.42 | 92.1 | 0.00 | 0 | 0/24 |
| self-spread-group | compare-lines | 14.22 | 92.6 | 0.00 | 0 | 0/24 |
| short-variable-exact | v47 | 4.14 | 23.0 | 0.00 | 0 | 0/24 |
| short-variable-exact | DuckDB | 4.72 | 19.6 | 0.00 | 0 | 0/24 |
| short-variable-exact | page-compared | 3.97 | 22.9 | 0.00 | 0 | 0/24 |
| short-variable-exact | compare-lines | 4.08 | 22.8 | 0.00 | 0 | 0/24 |
| short-be2-group | v47 | 2.92 | 15.3 | 0.00 | 0 | 0/24 |
| short-be2-group | DuckDB | 5.07 | 21.1 | 0.00 | 0 | 0/24 |
| short-be2-group | page-compared | 2.75 | 14.8 | 0.00 | 0 | 0/24 |
| short-be2-group | compare-lines | 2.97 | 14.6 | 0.00 | 0 | 0/24 |
| short-be16-group | v47 | 6.07 | 37.0 | 0.00 | 0 | 0/24 |
| short-be16-group | DuckDB | 4.78 | 19.2 | 0.00 | 0 | 0/24 |
| short-be16-group | page-compared | 5.97 | 36.0 | 0.00 | 0 | 0/24 |
| short-be16-group | compare-lines | 6.22 | 36.4 | 0.00 | 0 | 0/24 |
| short-collisions-exact | v47 | 3.07 | 15.7 | 0.00 | 0 | 0/24 |
| short-collisions-exact | DuckDB | 3.27 | 11.4 | 0.00 | 0 | 0/24 |
| short-collisions-exact | page-compared | 3.91 | 17.0 | 0.00 | 0 | 0/24 |
| short-collisions-exact | compare-lines | 3.63 | 18.3 | 0.00 | 0 | 0/24 |
| equal-none-small-exact | v47 | 3.74 | 21.4 | 0.00 | 0 | 0/24 |
| equal-none-small-exact | DuckDB | 4.07 | 17.2 | 0.00 | 0 | 0/24 |
| equal-none-small-exact | page-compared | 3.69 | 21.8 | 0.00 | 0 | 0/24 |
| equal-none-small-exact | compare-lines | 3.71 | 22.0 | 0.00 | 0 | 0/24 |
| equal-none-border-exact | v47 | 4.21 | 22.8 | 0.00 | 0 | 0/24 |
| equal-none-border-exact | DuckDB | 4.69 | 21.3 | 0.00 | 0 | 0/24 |
| equal-none-border-exact | page-compared | 4.16 | 22.9 | 0.00 | 0 | 0/24 |
| equal-none-border-exact | compare-lines | 4.18 | 23.5 | 0.00 | 0 | 0/24 |
| equal-none-medium-exact | v47 | 5.18 | 28.9 | 0.00 | 0 | 0/24 |
| equal-none-medium-exact | DuckDB | 6.58 | 30.7 | 0.00 | 0 | 0/24 |
| equal-none-medium-exact | page-compared | 4.86 | 27.5 | 0.00 | 0 | 0/24 |
| equal-none-medium-exact | compare-lines | 5.02 | 28.0 | 0.00 | 0 | 0/24 |
| equal-none-longer-exact | v47 | 7.82 | 44.1 | 0.00 | 0 | 0/24 |
| equal-none-longer-exact | DuckDB | 11.24 | 59.4 | 0.00 | 0 | 0/24 |
| equal-none-longer-exact | page-compared | 7.41 | 43.2 | 0.00 | 0 | 0/24 |
| equal-none-longer-exact | compare-lines | 7.71 | 44.0 | 0.00 | 0 | 0/24 |
| equal-snappy-longer-group | v47 | 9.27 | 57.6 | 0.00 | 0 | 0/24 |
| equal-snappy-longer-group | DuckDB | 11.58 | 60.8 | 0.00 | 0 | 0/24 |
| equal-snappy-longer-group | page-compared | 9.30 | 58.1 | 0.00 | 0 | 0/24 |
| equal-snappy-longer-group | compare-lines | 9.40 | 57.2 | 0.00 | 0 | 0/24 |
| equal-snappy-medium-group | v47 | 6.98 | 44.6 | 0.00 | 0 | 0/24 |
| equal-snappy-medium-group | DuckDB | 6.23 | 28.7 | 0.00 | 0 | 0/24 |
| equal-snappy-medium-group | page-compared | 6.81 | 43.9 | 0.00 | 0 | 0/24 |
| equal-snappy-medium-group | compare-lines | 6.96 | 44.2 | 0.00 | 0 | 0/24 |
| equal-snappy-border-group | v47 | 6.46 | 39.3 | 0.00 | 0 | 0/24 |
| equal-snappy-border-group | DuckDB | 4.98 | 21.8 | 0.00 | 0 | 0/24 |
| equal-snappy-border-group | page-compared | 6.40 | 38.9 | 0.00 | 0 | 0/24 |
| equal-snappy-border-group | compare-lines | 6.04 | 38.5 | 0.00 | 0 | 0/24 |
| equal-snappy-small-group | v47 | 5.02 | 32.5 | 0.00 | 0 | 0/24 |
| equal-snappy-small-group | DuckDB | 4.48 | 18.9 | 0.00 | 0 | 0/24 |
| equal-snappy-small-group | page-compared | 5.13 | 33.0 | 0.00 | 0 | 0/24 |
| equal-snappy-small-group | compare-lines | 5.24 | 32.7 | 0.00 | 0 | 0/24 |

[strings47-a](strings47-a-stats.csv) · [strings47-b](strings47-b-stats.csv)
