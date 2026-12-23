### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 57.74 | 230.1 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | publish-first | 27.73 | 122.6 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | exact-dense | 27.12 | 123.5 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | publish-dense | 27.17 | 122.6 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v47 | 26.97 | 124.4 | 0.00 | 0 | 0/20 |
| Q5 distinct users | DuckDB | 310.92 | 2409.0 | 0.00 | 0 | 0/20 |
| Q5 distinct users | publish-first | 101.23 | 698.1 | 0.00 | 0 | 0/20 |
| Q5 distinct users | exact-dense | 102.30 | 703.6 | 0.00 | 0 | 0/20 |
| Q5 distinct users | publish-dense | 102.61 | 708.4 | 0.00 | 0 | 0/20 |
| Q5 distinct users | v47 | 103.76 | 709.2 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 454.28 | 3483.5 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | publish-first | 257.61 | 1862.6 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | exact-dense | 251.62 | 1819.1 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | publish-dense | 253.44 | 1881.5 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v47 | 257.12 | 1857.9 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | DuckDB | 398.43 | 3065.0 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | publish-first | 255.49 | 1826.2 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | exact-dense | 261.26 | 1906.1 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | publish-dense | 254.49 | 1832.2 | 0.00 | 0 | 1/20 |
| Q13 phrase ranking | v47 | 251.26 | 1843.2 | 0.00 | 0 | 1/20 |
| report-Q15-100 | DuckDB | 574.07 | 4423.9 | 0.00 | 0 | 1/20 |
| report-Q15-100 | publish-first | 368.10 | 2718.1 | 0.00 | 0 | 0/20 |
| report-Q15-100 | exact-dense | 366.87 | 2696.7 | 0.00 | 0 | 0/20 |
| report-Q15-100 | publish-dense | 362.10 | 2653.0 | 0.00 | 0 | 0/20 |
| report-Q15-100 | v47 | 357.03 | 2594.1 | 0.00 | 0 | 0/20 |
| phrases8 | DuckDB | 40.72 | 260.1 | 0.00 | 0 | 0/20 |
| phrases8 | publish-first | 29.69 | 163.8 | 0.00 | 0 | 0/20 |
| phrases8 | exact-dense | 28.43 | 149.2 | 0.00 | 0 | 0/20 |
| phrases8 | publish-dense | 27.86 | 154.4 | 0.00 | 0 | 0/20 |
| phrases8 | v47 | 29.34 | 157.1 | 0.00 | 0 | 0/20 |
| top8 | DuckDB | 43.79 | 272.0 | 0.00 | 0 | 0/20 |
| top8 | publish-first | 35.39 | 170.5 | 0.00 | 0 | 0/20 |
| top8 | exact-dense | 33.96 | 168.0 | 0.00 | 0 | 0/20 |
| top8 | publish-dense | 34.74 | 172.9 | 0.00 | 0 | 0/20 |
| top8 | v47 | 33.45 | 169.1 | 0.00 | 0 | 0/20 |
| exact-Title-8 | DuckDB | 174.09 | 1190.4 | 0.00 | 0 | 0/20 |
| exact-Title-8 | publish-first | 128.69 | 794.9 | 0.00 | 0 | 0/20 |
| exact-Title-8 | exact-dense | 126.28 | 769.5 | 0.00 | 0 | 0/20 |
| exact-Title-8 | publish-dense | 128.40 | 790.5 | 0.00 | 0 | 0/20 |
| exact-Title-8 | v47 | 131.04 | 817.9 | 0.00 | 0 | 0/20 |
| exact-URL-8 | DuckDB | 152.83 | 1028.8 | 0.00 | 0 | 0/20 |
| exact-URL-8 | publish-first | 112.99 | 667.7 | 0.00 | 0 | 0/20 |
| exact-URL-8 | exact-dense | 109.84 | 643.9 | 0.00 | 0 | 0/20 |
| exact-URL-8 | publish-dense | 108.83 | 657.0 | 0.00 | 0 | 0/20 |
| exact-URL-8 | v47 | 109.01 | 673.1 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | DuckDB | 158.96 | 1079.0 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | publish-first | 119.49 | 707.0 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | exact-dense | 107.37 | 644.8 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | publish-dense | 107.97 | 649.2 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | v47 | 114.49 | 659.2 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | DuckDB | 5.74 | 25.7 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | publish-first | 1.42 | 5.5 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | exact-dense | 1.44 | 5.7 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | publish-dense | 1.35 | 5.5 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | v47 | 1.41 | 5.7 | 0.00 | 0 | 0/20 |
| self-hot-exact | DuckDB | 31.49 | 205.0 | 0.00 | 0 | 0/20 |
| self-hot-exact | publish-first | 14.08 | 89.1 | 0.00 | 0 | 0/20 |
| self-hot-exact | exact-dense | 13.01 | 73.7 | 0.00 | 0 | 0/20 |
| self-hot-exact | publish-dense | 14.83 | 92.7 | 0.00 | 0 | 0/20 |
| self-hot-exact | v47 | 12.24 | 81.3 | 0.00 | 0 | 0/20 |
| self-many-exact | DuckDB | 42.77 | 298.2 | 0.00 | 0 | 0/20 |
| self-many-exact | publish-first | 33.30 | 227.1 | 0.00 | 0 | 0/20 |
| self-many-exact | exact-dense | 30.78 | 211.9 | 0.00 | 0 | 0/20 |
| self-many-exact | publish-dense | 29.16 | 200.7 | 0.00 | 0 | 0/20 |
| self-many-exact | v47 | 33.96 | 230.7 | 0.00 | 0 | 0/20 |
| self-dict-exact | DuckDB | 5.09 | 26.2 | 0.00 | 0 | 0/20 |
| self-dict-exact | publish-first | 2.50 | 13.2 | 0.00 | 0 | 0/20 |
| self-dict-exact | exact-dense | 2.39 | 13.1 | 0.00 | 0 | 0/20 |
| self-dict-exact | publish-dense | 2.46 | 13.3 | 0.00 | 0 | 0/20 |
| self-dict-exact | v47 | 2.48 | 13.2 | 0.00 | 0 | 0/20 |
| self-spread-exact | DuckDB | 18.99 | 118.3 | 0.00 | 0 | 0/20 |
| self-spread-exact | publish-first | 8.72 | 55.3 | 0.00 | 0 | 0/20 |
| self-spread-exact | exact-dense | 8.87 | 56.0 | 0.00 | 0 | 0/20 |
| self-spread-exact | publish-dense | 9.19 | 56.9 | 0.00 | 0 | 0/20 |
| self-spread-exact | v47 | 8.84 | 56.9 | 0.00 | 0 | 0/20 |
| short-variable-exact | DuckDB | 4.81 | 20.2 | 0.00 | 0 | 0/20 |
| short-variable-exact | publish-first | 4.25 | 23.9 | 0.00 | 0 | 0/20 |
| short-variable-exact | exact-dense | 4.18 | 22.6 | 0.00 | 0 | 0/20 |
| short-variable-exact | publish-dense | 4.40 | 23.6 | 0.00 | 0 | 0/20 |
| short-variable-exact | v47 | 4.24 | 23.8 | 0.00 | 0 | 0/20 |
| short-be2-exact | DuckDB | 4.54 | 17.5 | 0.00 | 0 | 0/20 |
| short-be2-exact | publish-first | 2.02 | 8.4 | 0.00 | 0 | 0/20 |
| short-be2-exact | exact-dense | 2.00 | 8.0 | 0.00 | 0 | 0/20 |
| short-be2-exact | publish-dense | 1.95 | 8.3 | 0.00 | 0 | 0/20 |
| short-be2-exact | v47 | 2.18 | 8.5 | 0.00 | 0 | 0/20 |
| short-le3-exact | DuckDB | 3.66 | 14.4 | 0.00 | 0 | 0/20 |
| short-le3-exact | publish-first | 1.58 | 7.4 | 0.00 | 0 | 0/20 |
| short-le3-exact | exact-dense | 1.57 | 7.4 | 0.00 | 0 | 0/20 |
| short-le3-exact | publish-dense | 1.52 | 7.4 | 0.00 | 0 | 0/20 |
| short-le3-exact | v47 | 1.56 | 7.7 | 0.00 | 0 | 0/20 |
| short-be16-exact | DuckDB | 4.11 | 16.5 | 0.00 | 0 | 0/20 |
| short-be16-exact | publish-first | 4.86 | 29.8 | 0.00 | 0 | 0/20 |
| short-be16-exact | exact-dense | 4.84 | 29.3 | 0.00 | 0 | 0/20 |
| short-be16-exact | publish-dense | 4.73 | 27.7 | 0.00 | 0 | 0/20 |
| short-be16-exact | v47 | 4.84 | 29.4 | 0.00 | 0 | 0/20 |
| short-digits-exact | DuckDB | 3.95 | 15.0 | 0.00 | 0 | 0/20 |
| short-digits-exact | publish-first | 2.79 | 14.8 | 0.00 | 0 | 0/20 |
| short-digits-exact | exact-dense | 2.86 | 14.9 | 0.00 | 0 | 0/20 |
| short-digits-exact | publish-dense | 2.68 | 14.6 | 0.00 | 0 | 0/20 |
| short-digits-exact | v47 | 2.68 | 15.0 | 0.00 | 0 | 0/20 |
| short-collisions-exact | DuckDB | 2.99 | 10.7 | 0.00 | 0 | 0/20 |
| short-collisions-exact | publish-first | 2.56 | 15.7 | 0.00 | 0 | 0/20 |
| short-collisions-exact | exact-dense | 2.52 | 15.6 | 0.00 | 0 | 0/20 |
| short-collisions-exact | publish-dense | 2.55 | 15.6 | 0.00 | 0 | 0/20 |
| short-collisions-exact | v47 | 2.57 | 15.6 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | DuckDB | 4.16 | 17.6 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | publish-first | 3.65 | 22.0 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | exact-dense | 3.69 | 22.2 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | publish-dense | 3.69 | 22.0 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | v47 | 3.61 | 22.0 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | DuckDB | 4.62 | 20.5 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | publish-first | 4.18 | 22.6 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | exact-dense | 3.94 | 22.6 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | publish-dense | 3.83 | 21.2 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | v47 | 3.80 | 22.2 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | DuckDB | 6.45 | 31.1 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | publish-first | 4.74 | 26.5 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | exact-dense | 4.78 | 27.2 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | publish-dense | 4.87 | 27.3 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | v47 | 4.74 | 27.0 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | DuckDB | 10.19 | 56.7 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | publish-first | 7.15 | 39.5 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | exact-dense | 7.02 | 39.7 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | publish-dense | 7.00 | 39.4 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | v47 | 7.21 | 39.9 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | DuckDB | 4.16 | 18.8 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | publish-first | 3.86 | 22.1 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | exact-dense | 3.77 | 23.1 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | publish-dense | 3.77 | 23.2 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | v47 | 3.89 | 23.2 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | DuckDB | 5.54 | 26.8 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | publish-first | 4.74 | 27.3 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | exact-dense | 4.60 | 27.0 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | publish-dense | 4.68 | 26.3 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | v47 | 4.59 | 27.4 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | DuckDB | 10.89 | 57.2 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | publish-first | 7.38 | 42.9 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | exact-dense | 7.51 | 42.2 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | publish-dense | 7.45 | 42.1 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | v47 | 7.39 | 43.3 | 0.00 | 0 | 0/20 |
| large-4-exact | DuckDB | 41.35 | 296.3 | 0.00 | 0 | 0/20 |
| large-4-exact | publish-first | 53.69 | 345.2 | 0.00 | 0 | 0/20 |
| large-4-exact | exact-dense | 46.84 | 314.7 | 0.00 | 0 | 0/20 |
| large-4-exact | publish-dense | 43.22 | 304.4 | 0.00 | 0 | 0/20 |
| large-4-exact | v47 | 51.52 | 338.0 | 0.00 | 0 | 0/20 |
| large-12-exact | DuckDB | 113.86 | 870.0 | 0.00 | 0 | 0/20 |
| large-12-exact | publish-first | 233.62 | 1663.2 | 0.00 | 0 | 0/20 |
| large-12-exact | exact-dense | 199.52 | 1467.4 | 0.00 | 0 | 0/20 |
| large-12-exact | publish-dense | 193.37 | 1396.2 | 0.00 | 0 | 0/20 |
| large-12-exact | v47 | 217.07 | 1519.0 | 0.00 | 0 | 0/20 |
| large-17-exact | DuckDB | 207.43 | 1588.7 | 0.00 | 0 | 0/20 |
| large-17-exact | publish-first | 391.17 | 2850.4 | 0.00 | 0 | 0/20 |
| large-17-exact | exact-dense | 330.65 | 2480.2 | 0.00 | 0 | 0/20 |
| large-17-exact | publish-dense | 325.25 | 2424.9 | 0.00 | 0 | 0/20 |
| large-17-exact | v47 | 373.51 | 2747.1 | 0.00 | 0 | 0/20 |
| self-hot-group | DuckDB | 19.28 | 124.4 | 0.00 | 0 | 0/20 |
| self-hot-group | publish-first | 13.26 | 92.9 | 0.00 | 0 | 0/20 |
| self-hot-group | exact-dense | 13.55 | 94.6 | 0.00 | 0 | 0/20 |
| self-hot-group | publish-dense | 13.48 | 94.5 | 0.00 | 0 | 0/20 |
| self-hot-group | v47 | 13.62 | 94.0 | 0.00 | 0 | 0/20 |
| self-spread-group | DuckDB | 21.11 | 128.9 | 0.00 | 0 | 0/20 |
| self-spread-group | publish-first | 14.29 | 92.4 | 0.00 | 0 | 0/20 |
| self-spread-group | exact-dense | 14.34 | 99.1 | 0.00 | 0 | 0/20 |
| self-spread-group | publish-dense | 13.32 | 90.4 | 0.00 | 0 | 0/20 |
| self-spread-group | v47 | 14.33 | 98.9 | 0.00 | 0 | 0/20 |
| self-many-group | DuckDB | 41.85 | 297.4 | 0.00 | 0 | 0/20 |
| self-many-group | publish-first | 45.19 | 314.9 | 0.00 | 0 | 0/20 |
| self-many-group | exact-dense | 44.98 | 316.0 | 0.00 | 0 | 0/20 |
| self-many-group | publish-dense | 45.85 | 321.2 | 0.00 | 0 | 0/20 |
| self-many-group | v47 | 44.80 | 315.3 | 0.00 | 0 | 0/20 |
| self-dict-group | DuckDB | 6.12 | 31.1 | 0.00 | 0 | 0/20 |
| self-dict-group | publish-first | 3.95 | 26.1 | 0.00 | 0 | 0/20 |
| self-dict-group | exact-dense | 3.92 | 26.0 | 0.00 | 0 | 0/20 |
| self-dict-group | publish-dense | 4.07 | 26.8 | 0.00 | 0 | 0/20 |
| self-dict-group | v47 | 3.99 | 26.4 | 0.00 | 0 | 0/20 |

[publish48-a](publish48-a-stats.csv)
