### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 60.80 | 247.7 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | neighbor-all | 28.60 | 134.1 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | neighbor-wide | 28.47 | 135.9 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | neighbor-set | 29.90 | 140.9 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v47 | 30.45 | 142.2 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | DuckDB | 35.33 | 149.9 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | neighbor-all | 13.85 | 63.9 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | neighbor-wide | 13.96 | 63.2 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | neighbor-set | 13.68 | 64.6 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | v47 | 13.89 | 63.3 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 494.74 | 3812.9 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | neighbor-all | 287.29 | 2093.7 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | neighbor-wide | 284.51 | 2025.2 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | neighbor-set | 279.76 | 2040.2 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v47 | 295.01 | 2140.5 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | DuckDB | 493.56 | 3760.6 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | neighbor-all | 325.94 | 2363.0 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | neighbor-wide | 307.35 | 2233.0 | 0.00 | 0 | 1/20 |
| Q13 phrase ranking | neighbor-set | 351.05 | 2566.2 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | v47 | 337.33 | 2485.2 | 0.00 | 0 | 1/20 |
| equal-snappy-longer-group | DuckDB | 11.49 | 62.4 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-group | neighbor-all | 10.42 | 61.9 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-group | neighbor-wide | 10.14 | 62.7 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-group | neighbor-set | 9.94 | 62.6 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-group | v47 | 10.24 | 60.7 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | DuckDB | 11.11 | 59.6 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | neighbor-all | 8.31 | 45.8 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | neighbor-wide | 8.10 | 45.4 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | neighbor-set | 7.92 | 45.3 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | v47 | 8.00 | 43.9 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-group | DuckDB | 6.53 | 29.8 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-group | neighbor-all | 7.36 | 46.1 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-group | neighbor-wide | 7.52 | 46.0 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-group | neighbor-set | 7.24 | 44.8 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-group | v47 | 7.18 | 44.0 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | DuckDB | 5.97 | 28.5 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | neighbor-all | 5.26 | 29.6 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | neighbor-wide | 5.32 | 28.6 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | neighbor-set | 5.10 | 27.6 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | v47 | 5.32 | 28.2 | 0.00 | 0 | 0/20 |
| equal-snappy-border-group | DuckDB | 5.15 | 22.4 | 0.00 | 0 | 0/20 |
| equal-snappy-border-group | neighbor-all | 6.65 | 40.3 | 0.00 | 0 | 0/20 |
| equal-snappy-border-group | neighbor-wide | 6.48 | 40.0 | 0.00 | 0 | 0/20 |
| equal-snappy-border-group | neighbor-set | 6.55 | 40.8 | 0.00 | 0 | 0/20 |
| equal-snappy-border-group | v47 | 6.64 | 40.8 | 0.00 | 0 | 0/20 |
| equal-snappy-border-exact | DuckDB | 5.01 | 21.5 | 0.00 | 0 | 0/20 |
| equal-snappy-border-exact | neighbor-all | 4.35 | 23.4 | 0.00 | 0 | 0/20 |
| equal-snappy-border-exact | neighbor-wide | 4.36 | 23.8 | 0.00 | 0 | 0/20 |
| equal-snappy-border-exact | neighbor-set | 4.44 | 23.9 | 0.00 | 0 | 0/20 |
| equal-snappy-border-exact | v47 | 4.41 | 23.6 | 0.00 | 0 | 0/20 |
| equal-snappy-small-group | DuckDB | 4.60 | 20.7 | 0.00 | 0 | 0/20 |
| equal-snappy-small-group | neighbor-all | 5.55 | 34.0 | 0.00 | 0 | 0/20 |
| equal-snappy-small-group | neighbor-wide | 5.42 | 33.6 | 0.00 | 0 | 0/20 |
| equal-snappy-small-group | neighbor-set | 5.48 | 33.6 | 0.00 | 0 | 0/20 |
| equal-snappy-small-group | v47 | 5.52 | 34.1 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | DuckDB | 6.03 | 23.5 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | neighbor-all | 6.17 | 34.6 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | neighbor-wide | 5.25 | 29.4 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | neighbor-set | 5.17 | 26.2 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | v47 | 6.19 | 29.5 | 0.00 | 0 | 0/20 |
| equal-none-longer-group | DuckDB | 11.84 | 61.1 | 0.00 | 0 | 0/20 |
| equal-none-longer-group | neighbor-all | 9.68 | 58.6 | 0.00 | 0 | 0/20 |
| equal-none-longer-group | neighbor-wide | 9.80 | 59.4 | 0.00 | 0 | 0/20 |
| equal-none-longer-group | neighbor-set | 9.56 | 58.4 | 0.00 | 0 | 0/20 |
| equal-none-longer-group | v47 | 9.61 | 58.5 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | DuckDB | 11.95 | 60.7 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | neighbor-all | 7.77 | 44.2 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | neighbor-wide | 7.79 | 42.9 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | neighbor-set | 8.21 | 45.6 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | v47 | 8.59 | 44.5 | 0.00 | 0 | 0/20 |
| equal-none-medium-group | DuckDB | 6.54 | 31.5 | 0.00 | 0 | 0/20 |
| equal-none-medium-group | neighbor-all | 7.12 | 44.1 | 0.00 | 0 | 0/20 |
| equal-none-medium-group | neighbor-wide | 7.13 | 45.1 | 0.00 | 0 | 0/20 |
| equal-none-medium-group | neighbor-set | 7.30 | 44.6 | 0.00 | 0 | 0/20 |
| equal-none-medium-group | v47 | 7.36 | 44.6 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | DuckDB | 6.43 | 31.2 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | neighbor-all | 5.11 | 28.2 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | neighbor-wide | 5.16 | 28.7 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | neighbor-set | 5.00 | 28.6 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | v47 | 4.97 | 27.8 | 0.00 | 0 | 0/20 |
| equal-none-border-group | DuckDB | 5.32 | 24.0 | 0.00 | 0 | 0/20 |
| equal-none-border-group | neighbor-all | 6.63 | 40.0 | 0.00 | 0 | 0/20 |
| equal-none-border-group | neighbor-wide | 6.77 | 42.1 | 0.00 | 0 | 0/20 |
| equal-none-border-group | neighbor-set | 6.50 | 40.2 | 0.00 | 0 | 0/20 |
| equal-none-border-group | v47 | 6.68 | 41.2 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | DuckDB | 4.90 | 21.7 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | neighbor-all | 4.34 | 23.4 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | neighbor-wide | 4.36 | 24.0 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | neighbor-set | 4.37 | 23.9 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | v47 | 4.22 | 23.1 | 0.00 | 0 | 0/20 |
| equal-none-small-group | DuckDB | 4.93 | 20.3 | 0.00 | 0 | 0/20 |
| equal-none-small-group | neighbor-all | 5.69 | 33.0 | 0.00 | 0 | 0/20 |
| equal-none-small-group | neighbor-wide | 5.69 | 31.6 | 0.00 | 0 | 0/20 |
| equal-none-small-group | neighbor-set | 5.69 | 33.2 | 0.00 | 0 | 0/20 |
| equal-none-small-group | v47 | 5.57 | 32.2 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | DuckDB | 4.14 | 17.6 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | neighbor-all | 4.07 | 22.6 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | neighbor-wide | 3.95 | 22.4 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | neighbor-set | 4.20 | 23.6 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | v47 | 3.92 | 21.5 | 0.00 | 0 | 0/20 |
| report-Q15-8 | DuckDB | 67.35 | 435.9 | 0.00 | 0 | 0/20 |
| report-Q15-8 | neighbor-all | 54.66 | 312.6 | 0.00 | 0 | 0/20 |
| report-Q15-8 | neighbor-wide | 54.00 | 293.1 | 0.00 | 0 | 0/20 |
| report-Q15-8 | neighbor-set | 56.12 | 307.4 | 0.00 | 0 | 0/20 |
| report-Q15-8 | v47 | 52.58 | 281.3 | 0.00 | 0 | 0/20 |
| report-Q14-8 | DuckDB | 83.11 | 562.9 | 0.00 | 0 | 0/20 |
| report-Q14-8 | neighbor-all | 46.99 | 255.2 | 0.00 | 0 | 0/20 |
| report-Q14-8 | neighbor-wide | 46.70 | 248.4 | 0.00 | 0 | 0/20 |
| report-Q14-8 | neighbor-set | 47.01 | 250.3 | 0.00 | 0 | 0/20 |
| report-Q14-8 | v47 | 48.25 | 251.1 | 0.00 | 0 | 0/20 |
| large-27-exact | DuckDB | 368.37 | 2850.5 | 0.00 | 0 | 0/20 |
| large-27-exact | neighbor-all | 1054.05 | 8005.3 | 0.00 | 0 | 0/20 |
| large-27-exact | neighbor-wide | 971.82 | 7360.6 | 0.00 | 0 | 0/20 |
| large-27-exact | neighbor-set | 1002.22 | 7499.3 | 0.00 | 0 | 0/20 |
| large-27-exact | v47 | 1042.05 | 7860.4 | 0.00 | 0 | 0/20 |
| large-17-group | DuckDB | 291.26 | 2258.0 | 0.00 | 0 | 0/20 |
| large-17-group | neighbor-all | 488.09 | 3571.7 | 0.00 | 0 | 0/20 |
| large-17-group | neighbor-wide | 442.44 | 3203.0 | 0.00 | 0 | 0/20 |
| large-17-group | neighbor-set | 448.02 | 3286.6 | 0.00 | 0 | 0/20 |
| large-17-group | v47 | 453.19 | 3232.8 | 0.00 | 0 | 0/20 |
| large-4-exact | DuckDB | 42.37 | 293.5 | 0.00 | 0 | 0/20 |
| large-4-exact | neighbor-all | 60.88 | 390.0 | 0.00 | 0 | 0/20 |
| large-4-exact | neighbor-wide | 57.98 | 374.4 | 0.00 | 0 | 0/20 |
| large-4-exact | neighbor-set | 60.24 | 384.8 | 0.00 | 0 | 0/20 |
| large-4-exact | v47 | 57.87 | 374.0 | 0.00 | 0 | 0/20 |
| short-digits-exact | DuckDB | 5.27 | 22.7 | 0.00 | 0 | 0/20 |
| short-digits-exact | neighbor-all | 4.11 | 21.4 | 0.00 | 0 | 0/20 |
| short-digits-exact | neighbor-wide | 3.97 | 21.3 | 0.00 | 0 | 0/20 |
| short-digits-exact | neighbor-set | 4.35 | 23.5 | 0.00 | 0 | 0/20 |
| short-digits-exact | v47 | 3.68 | 21.2 | 0.00 | 0 | 0/20 |
| short-be3-exact | DuckDB | 4.46 | 18.0 | 0.00 | 0 | 0/20 |
| short-be3-exact | neighbor-all | 2.27 | 9.2 | 0.00 | 0 | 0/20 |
| short-be3-exact | neighbor-wide | 2.12 | 9.8 | 0.00 | 0 | 0/20 |
| short-be3-exact | neighbor-set | 2.18 | 9.5 | 0.00 | 0 | 0/20 |
| short-be3-exact | v47 | 2.26 | 9.3 | 0.00 | 0 | 0/20 |
| short-variable-exact | DuckDB | 6.49 | 27.5 | 0.00 | 0 | 0/20 |
| short-variable-exact | neighbor-all | 6.53 | 39.0 | 0.00 | 0 | 0/20 |
| short-variable-exact | neighbor-wide | 5.64 | 29.3 | 0.00 | 0 | 0/20 |
| short-variable-exact | neighbor-set | 6.25 | 34.4 | 0.00 | 0 | 0/20 |
| short-variable-exact | v47 | 5.89 | 35.0 | 0.00 | 0 | 0/20 |
| short-collisions-exact | DuckDB | 4.32 | 15.9 | 0.00 | 0 | 0/20 |
| short-collisions-exact | neighbor-all | 4.49 | 19.1 | 0.00 | 0 | 0/20 |
| short-collisions-exact | neighbor-wide | 4.27 | 18.9 | 0.00 | 0 | 0/20 |
| short-collisions-exact | neighbor-set | 4.23 | 18.7 | 0.00 | 0 | 0/20 |
| short-collisions-exact | v47 | 4.66 | 20.5 | 0.00 | 0 | 0/20 |
| self-dict-group | DuckDB | 6.48 | 32.9 | 0.00 | 0 | 0/20 |
| self-dict-group | neighbor-all | 4.33 | 26.2 | 0.00 | 0 | 0/20 |
| self-dict-group | neighbor-wide | 4.28 | 26.5 | 0.00 | 0 | 0/20 |
| self-dict-group | neighbor-set | 4.44 | 27.5 | 0.00 | 0 | 0/20 |
| self-dict-group | v47 | 4.26 | 26.8 | 0.00 | 0 | 0/20 |
| self-dict-exact | DuckDB | 6.00 | 30.4 | 0.00 | 0 | 0/20 |
| self-dict-exact | neighbor-all | 2.75 | 14.5 | 0.00 | 0 | 0/20 |
| self-dict-exact | neighbor-wide | 2.73 | 14.3 | 0.00 | 0 | 0/20 |
| self-dict-exact | neighbor-set | 2.78 | 14.4 | 0.00 | 0 | 0/20 |
| self-dict-exact | v47 | 2.85 | 14.3 | 0.00 | 0 | 0/20 |
| self-spread-group | DuckDB | 21.55 | 142.8 | 0.00 | 0 | 0/20 |
| self-spread-group | neighbor-all | 17.50 | 120.5 | 0.00 | 0 | 0/20 |
| self-spread-group | neighbor-wide | 14.68 | 99.3 | 0.00 | 0 | 0/20 |
| self-spread-group | neighbor-set | 14.21 | 99.4 | 0.00 | 0 | 0/20 |
| self-spread-group | v47 | 13.58 | 92.8 | 0.00 | 0 | 0/20 |
| self-spread-exact | DuckDB | 19.64 | 121.0 | 0.00 | 0 | 0/20 |
| self-spread-exact | neighbor-all | 13.62 | 87.5 | 0.00 | 0 | 0/20 |
| self-spread-exact | neighbor-wide | 9.94 | 63.5 | 0.00 | 0 | 0/20 |
| self-spread-exact | neighbor-set | 12.81 | 84.5 | 0.00 | 0 | 0/20 |
| self-spread-exact | v47 | 9.94 | 60.5 | 0.00 | 0 | 0/20 |
| self-many-group | DuckDB | 49.66 | 337.3 | 0.00 | 0 | 0/20 |
| self-many-group | neighbor-all | 55.79 | 384.1 | 0.00 | 0 | 0/20 |
| self-many-group | neighbor-wide | 52.60 | 359.8 | 0.00 | 0 | 0/20 |
| self-many-group | neighbor-set | 52.32 | 357.0 | 0.00 | 0 | 0/20 |
| self-many-group | v47 | 51.34 | 346.4 | 0.00 | 0 | 1/20 |
| self-many-exact | DuckDB | 45.20 | 301.5 | 0.00 | 0 | 0/20 |
| self-many-exact | neighbor-all | 37.47 | 251.8 | 0.00 | 0 | 0/20 |
| self-many-exact | neighbor-wide | 37.91 | 256.6 | 0.00 | 0 | 0/20 |
| self-many-exact | neighbor-set | 38.09 | 260.4 | 0.00 | 0 | 0/20 |
| self-many-exact | v47 | 32.76 | 225.5 | 0.00 | 0 | 0/20 |
| self-hot-group | DuckDB | 20.67 | 130.5 | 0.00 | 0 | 0/20 |
| self-hot-group | neighbor-all | 9.41 | 60.7 | 0.00 | 0 | 0/20 |
| self-hot-group | neighbor-wide | 15.23 | 104.7 | 0.00 | 0 | 0/20 |
| self-hot-group | neighbor-set | 14.71 | 102.2 | 0.00 | 0 | 0/20 |
| self-hot-group | v47 | 14.56 | 101.4 | 0.00 | 0 | 0/20 |
| self-hot-exact | DuckDB | 19.92 | 128.8 | 0.00 | 0 | 0/20 |
| self-hot-exact | neighbor-all | 7.50 | 46.3 | 0.00 | 0 | 0/20 |
| self-hot-exact | neighbor-wide | 10.13 | 65.2 | 0.00 | 0 | 0/20 |
| self-hot-exact | neighbor-set | 7.79 | 45.6 | 0.00 | 0 | 0/20 |
| self-hot-exact | v47 | 10.36 | 63.4 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | DuckDB | 6.87 | 31.2 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | neighbor-all | 1.72 | 6.4 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | neighbor-wide | 1.84 | 6.7 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | neighbor-set | 1.77 | 6.2 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | v47 | 1.68 | 6.2 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | DuckDB | 190.21 | 1341.5 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | neighbor-all | 127.56 | 807.7 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | neighbor-wide | 129.41 | 776.5 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | neighbor-set | 120.50 | 707.2 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | v47 | 135.69 | 805.8 | 0.00 | 0 | 0/20 |
| exact-URL-8 | DuckDB | 168.18 | 1156.6 | 0.00 | 0 | 0/20 |
| exact-URL-8 | neighbor-all | 118.09 | 697.6 | 0.00 | 0 | 0/20 |
| exact-URL-8 | neighbor-wide | 131.72 | 781.2 | 0.00 | 0 | 0/20 |
| exact-URL-8 | neighbor-set | 113.25 | 680.5 | 0.00 | 0 | 0/20 |
| exact-URL-8 | v47 | 122.02 | 759.8 | 0.00 | 0 | 0/20 |
| exact-Title-8 | DuckDB | 204.52 | 1359.5 | 0.00 | 0 | 0/20 |
| exact-Title-8 | neighbor-all | 139.30 | 863.9 | 0.00 | 0 | 0/20 |
| exact-Title-8 | neighbor-wide | 138.28 | 856.4 | 0.00 | 0 | 0/20 |
| exact-Title-8 | neighbor-set | 139.57 | 882.6 | 0.00 | 0 | 0/20 |
| exact-Title-8 | v47 | 153.23 | 952.9 | 0.00 | 0 | 0/20 |
| top8 | DuckDB | 42.94 | 277.2 | 0.00 | 0 | 0/20 |
| top8 | neighbor-all | 33.24 | 170.9 | 0.00 | 0 | 0/20 |
| top8 | neighbor-wide | 33.89 | 170.7 | 0.00 | 0 | 0/20 |
| top8 | neighbor-set | 34.67 | 172.7 | 0.00 | 0 | 0/20 |
| top8 | v47 | 35.30 | 178.7 | 0.00 | 0 | 0/20 |
| phrases8 | DuckDB | 43.13 | 270.6 | 0.00 | 0 | 0/20 |
| phrases8 | neighbor-all | 30.45 | 169.4 | 0.00 | 0 | 0/20 |
| phrases8 | neighbor-wide | 31.87 | 170.1 | 0.00 | 0 | 0/20 |
| phrases8 | neighbor-set | 29.84 | 167.8 | 0.00 | 0 | 0/20 |
| phrases8 | v47 | 30.82 | 170.3 | 0.00 | 0 | 0/20 |

[neighbor48-b](neighbor48-b-stats.csv)
