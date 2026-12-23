### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | v47 | 27.98 | 133.1 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | DuckDB | 62.70 | 256.4 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | page-compared | 27.93 | 128.8 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | compare-lines | 30.27 | 134.4 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v47 | 12.99 | 58.5 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | DuckDB | 34.55 | 142.7 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | page-compared | 13.17 | 59.4 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | compare-lines | 13.21 | 59.0 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | v47 | 263.64 | 1903.8 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | DuckDB | 397.10 | 3051.8 | 0.00 | 0 | 1/12 |
| Q6 distinct phrases | page-compared | 293.49 | 2144.0 | 0.00 | 0 | 1/12 |
| Q6 distinct phrases | compare-lines | 263.11 | 1891.2 | 0.00 | 0 | 2/12 |
| Q13 phrase ranking | v47 | 267.69 | 1946.7 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | DuckDB | 450.24 | 3457.1 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | page-compared | 266.14 | 1885.4 | 0.00 | 0 | 1/12 |
| Q13 phrase ranking | compare-lines | 255.69 | 1856.2 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v47 | 436.21 | 3154.3 | 0.00 | 0 | 2/12 |
| report-Q14-100 | DuckDB | 957.78 | 7470.4 | 13.96 | 0 | 12/12 |
| report-Q14-100 | page-compared | 407.89 | 2962.7 | 0.00 | 0 | 2/12 |
| report-Q14-100 | compare-lines | 425.29 | 3048.7 | 0.00 | 0 | 2/12 |
| report-Q15-100 | v47 | 392.98 | 2848.7 | 0.00 | 0 | 0/12 |
| report-Q15-100 | DuckDB | 639.41 | 4823.3 | 0.00 | 0 | 0/12 |
| report-Q15-100 | page-compared | 369.58 | 2681.9 | 0.00 | 0 | 0/12 |
| report-Q15-100 | compare-lines | 362.24 | 2647.0 | 0.00 | 0 | 0/12 |
| exact-Title-8 | v47 | 139.24 | 894.3 | 0.00 | 0 | 0/12 |
| exact-Title-8 | DuckDB | 190.39 | 1260.7 | 0.00 | 0 | 0/12 |
| exact-Title-8 | page-compared | 131.08 | 774.8 | 0.00 | 0 | 0/12 |
| exact-Title-8 | compare-lines | 122.10 | 760.6 | 0.00 | 0 | 0/12 |
| exact-URL-8 | v47 | 115.90 | 701.7 | 0.00 | 0 | 0/12 |
| exact-URL-8 | DuckDB | 166.72 | 1111.8 | 0.00 | 0 | 0/12 |
| exact-URL-8 | page-compared | 125.08 | 746.4 | 0.00 | 0 | 0/12 |
| exact-URL-8 | compare-lines | 109.47 | 649.8 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | v47 | 120.45 | 718.1 | 0.00 | 0 | 1/12 |
| exact-Referer-8 | DuckDB | 192.43 | 1306.7 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | page-compared | 131.81 | 793.9 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | compare-lines | 135.49 | 813.5 | 0.00 | 0 | 1/12 |
| mix-long | v47 | 17.90 | 109.0 | 0.00 | 0 | 0/12 |
| mix-long | DuckDB | 18.84 | 112.3 | 0.00 | 0 | 0/12 |
| mix-long | page-compared | 17.34 | 102.6 | 0.00 | 0 | 0/12 |
| mix-long | compare-lines | 17.34 | 100.0 | 0.00 | 0 | 0/12 |
| exact-MobilePhoneModel-8 | v47 | 1.32 | 5.4 | 0.00 | 0 | 0/12 |
| exact-MobilePhoneModel-8 | DuckDB | 5.52 | 25.0 | 0.00 | 0 | 0/12 |
| exact-MobilePhoneModel-8 | page-compared | 1.36 | 5.5 | 0.00 | 0 | 0/12 |
| exact-MobilePhoneModel-8 | compare-lines | 1.31 | 5.5 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | v47 | 87.73 | 604.4 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | DuckDB | 58.34 | 385.2 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | page-compared | 88.53 | 617.7 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | compare-lines | 90.49 | 636.3 | 0.00 | 0 | 0/12 |
| self-hot-group | v47 | 14.41 | 98.9 | 0.00 | 0 | 0/12 |
| self-hot-group | DuckDB | 22.13 | 147.8 | 0.00 | 0 | 0/12 |
| self-hot-group | page-compared | 13.86 | 95.7 | 0.00 | 0 | 0/12 |
| self-hot-group | compare-lines | 14.04 | 96.8 | 0.00 | 0 | 0/12 |
| self-dict-group | v47 | 5.11 | 31.8 | 0.00 | 0 | 0/12 |
| self-dict-group | DuckDB | 9.57 | 53.4 | 0.00 | 0 | 0/12 |
| self-dict-group | page-compared | 4.93 | 29.6 | 0.00 | 0 | 0/12 |
| self-dict-group | compare-lines | 5.18 | 31.5 | 0.00 | 0 | 0/12 |
| self-spread-group | v47 | 14.57 | 99.5 | 0.00 | 0 | 0/12 |
| self-spread-group | DuckDB | 21.34 | 135.1 | 0.00 | 0 | 0/12 |
| self-spread-group | page-compared | 14.63 | 96.0 | 0.00 | 0 | 0/12 |
| self-spread-group | compare-lines | 16.48 | 98.5 | 0.00 | 0 | 0/12 |
| short-variable-exact | v47 | 3.91 | 22.9 | 0.00 | 0 | 0/12 |
| short-variable-exact | DuckDB | 4.77 | 20.4 | 0.00 | 0 | 0/12 |
| short-variable-exact | page-compared | 3.92 | 22.7 | 0.00 | 0 | 0/12 |
| short-variable-exact | compare-lines | 4.13 | 22.3 | 0.00 | 0 | 0/12 |
| short-be2-group | v47 | 2.65 | 14.7 | 0.00 | 0 | 0/12 |
| short-be2-group | DuckDB | 3.94 | 16.1 | 0.00 | 0 | 0/12 |
| short-be2-group | page-compared | 2.57 | 14.6 | 0.00 | 0 | 0/12 |
| short-be2-group | compare-lines | 2.47 | 14.6 | 0.00 | 0 | 0/12 |
| short-be16-group | v47 | 5.89 | 36.6 | 0.00 | 0 | 0/12 |
| short-be16-group | DuckDB | 4.75 | 19.3 | 0.00 | 0 | 0/12 |
| short-be16-group | page-compared | 5.82 | 36.3 | 0.00 | 0 | 0/12 |
| short-be16-group | compare-lines | 6.11 | 36.4 | 0.00 | 0 | 0/12 |
| short-collisions-exact | v47 | 2.49 | 15.5 | 0.00 | 0 | 0/12 |
| short-collisions-exact | DuckDB | 2.74 | 10.5 | 0.00 | 0 | 0/12 |
| short-collisions-exact | page-compared | 2.71 | 16.8 | 0.00 | 0 | 0/12 |
| short-collisions-exact | compare-lines | 2.79 | 17.7 | 0.00 | 0 | 0/12 |
| equal-none-small-exact | v47 | 3.49 | 20.5 | 0.00 | 0 | 0/12 |
| equal-none-small-exact | DuckDB | 3.78 | 16.9 | 0.00 | 0 | 0/12 |
| equal-none-small-exact | page-compared | 3.64 | 21.1 | 0.00 | 0 | 0/12 |
| equal-none-small-exact | compare-lines | 3.57 | 21.8 | 0.00 | 0 | 0/12 |
| equal-none-border-exact | v47 | 3.91 | 21.3 | 0.00 | 0 | 0/12 |
| equal-none-border-exact | DuckDB | 4.25 | 19.4 | 0.00 | 0 | 0/12 |
| equal-none-border-exact | page-compared | 3.75 | 20.4 | 0.00 | 0 | 0/12 |
| equal-none-border-exact | compare-lines | 3.91 | 21.8 | 0.00 | 0 | 0/12 |
| equal-none-medium-exact | v47 | 4.82 | 27.0 | 0.00 | 0 | 0/12 |
| equal-none-medium-exact | DuckDB | 6.12 | 28.8 | 0.00 | 0 | 0/12 |
| equal-none-medium-exact | page-compared | 4.83 | 26.2 | 0.00 | 0 | 0/12 |
| equal-none-medium-exact | compare-lines | 4.78 | 27.1 | 0.00 | 0 | 0/12 |
| equal-none-longer-exact | v47 | 7.82 | 43.4 | 0.00 | 0 | 0/12 |
| equal-none-longer-exact | DuckDB | 11.07 | 58.9 | 0.00 | 0 | 0/12 |
| equal-none-longer-exact | page-compared | 7.50 | 43.7 | 0.00 | 0 | 0/12 |
| equal-none-longer-exact | compare-lines | 7.71 | 46.1 | 0.00 | 0 | 0/12 |
| equal-snappy-longer-group | v47 | 9.10 | 56.2 | 0.00 | 0 | 0/12 |
| equal-snappy-longer-group | DuckDB | 10.87 | 59.7 | 0.00 | 0 | 0/12 |
| equal-snappy-longer-group | page-compared | 9.15 | 57.0 | 0.00 | 0 | 0/12 |
| equal-snappy-longer-group | compare-lines | 9.22 | 57.0 | 0.00 | 0 | 0/12 |
| equal-snappy-medium-group | v47 | 7.57 | 47.2 | 0.00 | 0 | 0/12 |
| equal-snappy-medium-group | DuckDB | 7.02 | 31.3 | 0.00 | 0 | 0/12 |
| equal-snappy-medium-group | page-compared | 7.37 | 45.5 | 0.00 | 0 | 0/12 |
| equal-snappy-medium-group | compare-lines | 7.93 | 47.2 | 0.00 | 0 | 0/12 |
| equal-snappy-border-group | v47 | 7.31 | 42.0 | 0.00 | 0 | 0/12 |
| equal-snappy-border-group | DuckDB | 5.89 | 24.6 | 0.00 | 0 | 0/12 |
| equal-snappy-border-group | page-compared | 6.53 | 38.6 | 0.00 | 0 | 0/12 |
| equal-snappy-border-group | compare-lines | 6.41 | 39.6 | 0.00 | 0 | 0/12 |
| equal-snappy-small-group | v47 | 5.11 | 32.5 | 0.00 | 0 | 0/12 |
| equal-snappy-small-group | DuckDB | 4.50 | 18.8 | 0.00 | 0 | 0/12 |
| equal-snappy-small-group | page-compared | 5.14 | 33.0 | 0.00 | 0 | 0/12 |
| equal-snappy-small-group | compare-lines | 5.21 | 32.7 | 0.00 | 0 | 0/12 |

[strings47-a](strings47-a-stats.csv)
