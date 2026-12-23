### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 63.06 | 265.0 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | neighbor-set | 28.47 | 133.2 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | neighbor-wide | 28.99 | 131.4 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | neighbor-all | 29.46 | 134.0 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v47 | 30.16 | 141.2 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | DuckDB | 35.52 | 144.2 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | neighbor-set | 13.27 | 60.3 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | neighbor-wide | 13.24 | 60.2 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | neighbor-all | 13.64 | 60.0 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | v47 | 13.28 | 60.0 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 540.80 | 4041.5 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | neighbor-set | 364.66 | 2677.7 | 0.00 | 0 | 2/20 |
| Q6 distinct phrases | neighbor-wide | 374.56 | 2712.5 | 0.00 | 0 | 1/20 |
| Q6 distinct phrases | neighbor-all | 315.78 | 2271.6 | 0.00 | 0 | 1/20 |
| Q6 distinct phrases | v47 | 337.43 | 2418.8 | 0.00 | 0 | 1/20 |
| Q13 phrase ranking | DuckDB | 522.65 | 4032.5 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | neighbor-set | 331.42 | 2422.1 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | neighbor-wide | 316.48 | 2249.9 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | neighbor-all | 345.28 | 2509.3 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | v47 | 302.90 | 2198.3 | 0.00 | 0 | 0/20 |
| phrases8 | DuckDB | 42.64 | 273.4 | 0.00 | 0 | 0/20 |
| phrases8 | neighbor-set | 31.67 | 172.7 | 0.00 | 0 | 0/20 |
| phrases8 | neighbor-wide | 30.19 | 173.7 | 0.00 | 0 | 0/20 |
| phrases8 | neighbor-all | 31.44 | 171.6 | 0.00 | 0 | 0/20 |
| phrases8 | v47 | 30.98 | 167.3 | 0.00 | 0 | 0/20 |
| top8 | DuckDB | 57.73 | 369.9 | 0.00 | 0 | 0/20 |
| top8 | neighbor-set | 41.39 | 218.1 | 0.00 | 0 | 0/20 |
| top8 | neighbor-wide | 43.71 | 236.7 | 0.00 | 0 | 0/20 |
| top8 | neighbor-all | 38.27 | 203.3 | 0.00 | 0 | 0/20 |
| top8 | v47 | 38.71 | 205.8 | 0.00 | 0 | 0/20 |
| exact-Title-8 | DuckDB | 219.51 | 1441.8 | 0.00 | 0 | 0/20 |
| exact-Title-8 | neighbor-set | 150.06 | 932.5 | 0.00 | 0 | 0/20 |
| exact-Title-8 | neighbor-wide | 142.60 | 899.2 | 0.00 | 0 | 0/20 |
| exact-Title-8 | neighbor-all | 154.34 | 965.3 | 0.00 | 0 | 0/20 |
| exact-Title-8 | v47 | 142.96 | 903.1 | 0.00 | 0 | 0/20 |
| exact-URL-8 | DuckDB | 175.83 | 1216.7 | 0.00 | 0 | 0/20 |
| exact-URL-8 | neighbor-set | 133.37 | 808.5 | 0.00 | 0 | 0/20 |
| exact-URL-8 | neighbor-wide | 126.86 | 776.9 | 0.00 | 0 | 0/20 |
| exact-URL-8 | neighbor-all | 151.40 | 959.0 | 0.00 | 0 | 0/20 |
| exact-URL-8 | v47 | 136.89 | 852.3 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | DuckDB | 178.21 | 1219.6 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | neighbor-set | 131.32 | 810.5 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | neighbor-wide | 140.49 | 892.5 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | neighbor-all | 127.11 | 756.1 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | v47 | 139.79 | 843.6 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | DuckDB | 6.98 | 29.0 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | neighbor-set | 1.63 | 6.3 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | neighbor-wide | 1.69 | 6.2 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | neighbor-all | 1.68 | 6.4 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | v47 | 1.65 | 6.4 | 0.00 | 0 | 0/20 |
| self-hot-exact | DuckDB | 22.51 | 141.2 | 0.00 | 0 | 0/20 |
| self-hot-exact | neighbor-set | 8.42 | 48.2 | 0.00 | 0 | 0/20 |
| self-hot-exact | neighbor-wide | 11.01 | 68.9 | 0.00 | 0 | 0/20 |
| self-hot-exact | neighbor-all | 8.12 | 50.0 | 0.00 | 0 | 0/20 |
| self-hot-exact | v47 | 10.08 | 65.4 | 0.00 | 0 | 0/20 |
| self-hot-group | DuckDB | 22.16 | 140.0 | 0.00 | 0 | 0/20 |
| self-hot-group | neighbor-set | 15.19 | 104.5 | 0.00 | 0 | 0/20 |
| self-hot-group | neighbor-wide | 15.56 | 107.0 | 0.00 | 0 | 0/20 |
| self-hot-group | neighbor-all | 10.12 | 63.1 | 0.00 | 0 | 0/20 |
| self-hot-group | v47 | 14.77 | 102.9 | 0.00 | 0 | 0/20 |
| self-many-exact | DuckDB | 48.58 | 339.8 | 0.00 | 0 | 0/20 |
| self-many-exact | neighbor-set | 42.49 | 279.3 | 0.00 | 0 | 0/20 |
| self-many-exact | neighbor-wide | 41.11 | 290.3 | 0.00 | 0 | 0/20 |
| self-many-exact | neighbor-all | 38.08 | 264.0 | 0.00 | 0 | 0/20 |
| self-many-exact | v47 | 36.16 | 247.3 | 0.00 | 0 | 0/20 |
| self-many-group | DuckDB | 61.17 | 423.9 | 0.00 | 0 | 0/20 |
| self-many-group | neighbor-set | 63.01 | 435.9 | 0.00 | 0 | 0/20 |
| self-many-group | neighbor-wide | 62.10 | 430.1 | 0.00 | 0 | 0/20 |
| self-many-group | neighbor-all | 67.49 | 476.9 | 0.00 | 0 | 0/20 |
| self-many-group | v47 | 59.34 | 414.9 | 0.00 | 0 | 0/20 |
| self-spread-exact | DuckDB | 20.39 | 124.2 | 0.00 | 0 | 0/20 |
| self-spread-exact | neighbor-set | 13.05 | 84.5 | 0.00 | 0 | 0/20 |
| self-spread-exact | neighbor-wide | 10.51 | 64.7 | 0.00 | 0 | 0/20 |
| self-spread-exact | neighbor-all | 13.42 | 87.0 | 0.00 | 0 | 0/20 |
| self-spread-exact | v47 | 9.58 | 61.6 | 0.00 | 0 | 0/20 |
| self-spread-group | DuckDB | 22.74 | 141.7 | 0.00 | 0 | 0/20 |
| self-spread-group | neighbor-set | 15.49 | 101.5 | 0.00 | 0 | 0/20 |
| self-spread-group | neighbor-wide | 15.85 | 110.2 | 0.00 | 0 | 0/20 |
| self-spread-group | neighbor-all | 18.87 | 130.7 | 0.00 | 0 | 0/20 |
| self-spread-group | v47 | 14.52 | 100.7 | 0.00 | 0 | 0/20 |
| self-dict-exact | DuckDB | 5.51 | 27.3 | 0.00 | 0 | 0/20 |
| self-dict-exact | neighbor-set | 2.69 | 13.9 | 0.00 | 0 | 0/20 |
| self-dict-exact | neighbor-wide | 2.64 | 13.4 | 0.00 | 0 | 0/20 |
| self-dict-exact | neighbor-all | 2.68 | 13.5 | 0.00 | 0 | 0/20 |
| self-dict-exact | v47 | 2.67 | 13.5 | 0.00 | 0 | 0/20 |
| self-dict-group | DuckDB | 6.47 | 33.2 | 0.00 | 0 | 0/20 |
| self-dict-group | neighbor-set | 4.31 | 27.8 | 0.00 | 0 | 0/20 |
| self-dict-group | neighbor-wide | 4.28 | 26.8 | 0.00 | 0 | 0/20 |
| self-dict-group | neighbor-all | 4.14 | 26.0 | 0.00 | 0 | 0/20 |
| self-dict-group | v47 | 4.38 | 27.4 | 0.00 | 0 | 0/20 |
| short-collisions-exact | DuckDB | 3.73 | 13.2 | 0.00 | 0 | 0/20 |
| short-collisions-exact | neighbor-set | 3.88 | 16.9 | 0.00 | 0 | 0/20 |
| short-collisions-exact | neighbor-wide | 3.86 | 17.0 | 0.00 | 0 | 0/20 |
| short-collisions-exact | neighbor-all | 3.79 | 17.1 | 0.00 | 0 | 0/20 |
| short-collisions-exact | v47 | 3.73 | 17.7 | 0.00 | 0 | 0/20 |
| short-variable-exact | DuckDB | 5.33 | 22.1 | 0.00 | 0 | 0/20 |
| short-variable-exact | neighbor-set | 4.27 | 24.1 | 0.00 | 0 | 0/20 |
| short-variable-exact | neighbor-wide | 4.52 | 24.5 | 0.00 | 0 | 0/20 |
| short-variable-exact | neighbor-all | 4.55 | 24.6 | 0.00 | 0 | 0/20 |
| short-variable-exact | v47 | 4.42 | 24.6 | 0.00 | 0 | 0/20 |
| short-be3-exact | DuckDB | 4.20 | 16.6 | 0.00 | 0 | 0/20 |
| short-be3-exact | neighbor-set | 1.97 | 9.4 | 0.00 | 0 | 0/20 |
| short-be3-exact | neighbor-wide | 2.03 | 9.1 | 0.00 | 0 | 0/20 |
| short-be3-exact | neighbor-all | 1.95 | 9.4 | 0.00 | 0 | 0/20 |
| short-be3-exact | v47 | 2.01 | 9.1 | 0.00 | 0 | 0/20 |
| short-digits-exact | DuckDB | 4.31 | 17.0 | 0.00 | 0 | 0/20 |
| short-digits-exact | neighbor-set | 2.93 | 16.1 | 0.00 | 0 | 0/20 |
| short-digits-exact | neighbor-wide | 3.03 | 15.8 | 0.00 | 0 | 0/20 |
| short-digits-exact | neighbor-all | 3.06 | 15.8 | 0.00 | 0 | 0/20 |
| short-digits-exact | v47 | 3.04 | 16.1 | 0.00 | 0 | 0/20 |
| large-4-exact | DuckDB | 54.86 | 387.3 | 0.00 | 0 | 0/20 |
| large-4-exact | neighbor-set | 67.92 | 435.2 | 0.00 | 0 | 0/20 |
| large-4-exact | neighbor-wide | 68.11 | 440.8 | 0.00 | 0 | 0/20 |
| large-4-exact | neighbor-all | 67.61 | 450.3 | 0.00 | 0 | 0/20 |
| large-4-exact | v47 | 68.81 | 443.0 | 0.00 | 0 | 0/20 |
| large-17-group | DuckDB | 257.63 | 1977.0 | 0.00 | 0 | 0/20 |
| large-17-group | neighbor-set | 509.53 | 3554.7 | 0.00 | 0 | 0/20 |
| large-17-group | neighbor-wide | 484.41 | 3500.2 | 0.00 | 0 | 0/20 |
| large-17-group | neighbor-all | 510.87 | 3574.7 | 0.00 | 0 | 0/20 |
| large-17-group | v47 | 481.07 | 3507.8 | 0.00 | 0 | 0/20 |
| large-27-exact | DuckDB | 449.62 | 3466.5 | 0.00 | 0 | 0/20 |
| large-27-exact | neighbor-set | 1010.69 | 7628.3 | 0.00 | 0 | 0/20 |
| large-27-exact | neighbor-wide | 1100.16 | 8417.4 | 0.00 | 0 | 0/20 |
| large-27-exact | neighbor-all | 1147.06 | 8688.6 | 0.00 | 0 | 0/20 |
| large-27-exact | v47 | 1056.97 | 7962.1 | 0.00 | 0 | 0/20 |
| report-Q14-8 | DuckDB | 84.94 | 577.7 | 0.00 | 0 | 0/20 |
| report-Q14-8 | neighbor-set | 51.61 | 272.4 | 0.00 | 0 | 0/20 |
| report-Q14-8 | neighbor-wide | 49.14 | 265.7 | 0.00 | 0 | 0/20 |
| report-Q14-8 | neighbor-all | 49.76 | 267.6 | 0.00 | 0 | 0/20 |
| report-Q14-8 | v47 | 52.18 | 291.6 | 0.00 | 0 | 0/20 |
| report-Q15-8 | DuckDB | 60.87 | 399.4 | 0.00 | 0 | 0/20 |
| report-Q15-8 | neighbor-set | 50.54 | 272.7 | 0.00 | 0 | 0/20 |
| report-Q15-8 | neighbor-wide | 49.98 | 270.9 | 0.00 | 0 | 0/20 |
| report-Q15-8 | neighbor-all | 50.69 | 264.7 | 0.00 | 0 | 0/20 |
| report-Q15-8 | v47 | 49.01 | 264.0 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | DuckDB | 4.08 | 17.3 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | neighbor-set | 4.01 | 23.0 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | neighbor-wide | 4.05 | 22.1 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | neighbor-all | 4.06 | 22.5 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | v47 | 3.96 | 22.4 | 0.00 | 0 | 0/20 |
| equal-none-small-group | DuckDB | 4.78 | 19.7 | 0.00 | 0 | 0/20 |
| equal-none-small-group | neighbor-set | 5.60 | 33.8 | 0.00 | 0 | 0/20 |
| equal-none-small-group | neighbor-wide | 5.35 | 34.0 | 0.00 | 0 | 0/20 |
| equal-none-small-group | neighbor-all | 5.41 | 33.3 | 0.00 | 0 | 0/20 |
| equal-none-small-group | v47 | 5.46 | 33.6 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | DuckDB | 5.33 | 23.4 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | neighbor-set | 4.56 | 24.8 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | neighbor-wide | 4.43 | 24.7 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | neighbor-all | 4.54 | 24.6 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | v47 | 4.30 | 23.3 | 0.00 | 0 | 0/20 |
| equal-none-border-group | DuckDB | 6.02 | 25.0 | 0.00 | 0 | 0/20 |
| equal-none-border-group | neighbor-set | 6.76 | 40.6 | 0.00 | 0 | 0/20 |
| equal-none-border-group | neighbor-wide | 6.99 | 41.5 | 0.00 | 0 | 0/20 |
| equal-none-border-group | neighbor-all | 6.84 | 40.5 | 0.00 | 0 | 0/20 |
| equal-none-border-group | v47 | 6.85 | 40.9 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | DuckDB | 6.28 | 30.4 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | neighbor-set | 5.14 | 27.9 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | neighbor-wide | 5.13 | 28.6 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | neighbor-all | 4.95 | 28.1 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | v47 | 5.06 | 27.2 | 0.00 | 0 | 0/20 |
| equal-none-medium-group | DuckDB | 6.86 | 32.9 | 0.00 | 0 | 0/20 |
| equal-none-medium-group | neighbor-set | 7.34 | 46.0 | 0.00 | 0 | 0/20 |
| equal-none-medium-group | neighbor-wide | 7.51 | 44.1 | 0.00 | 0 | 0/20 |
| equal-none-medium-group | neighbor-all | 7.38 | 45.4 | 0.00 | 0 | 0/20 |
| equal-none-medium-group | v47 | 7.34 | 46.1 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | DuckDB | 11.72 | 61.1 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | neighbor-set | 8.37 | 43.3 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | neighbor-wide | 8.02 | 44.4 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | neighbor-all | 8.15 | 44.3 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | v47 | 8.09 | 43.1 | 0.00 | 0 | 0/20 |
| equal-none-longer-group | DuckDB | 11.67 | 60.7 | 0.00 | 0 | 0/20 |
| equal-none-longer-group | neighbor-set | 9.46 | 57.4 | 0.00 | 0 | 0/20 |
| equal-none-longer-group | neighbor-wide | 9.32 | 57.1 | 0.00 | 0 | 0/20 |
| equal-none-longer-group | neighbor-all | 9.44 | 56.8 | 0.00 | 0 | 0/20 |
| equal-none-longer-group | v47 | 9.29 | 57.7 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | DuckDB | 4.25 | 18.5 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | neighbor-set | 4.17 | 23.7 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | neighbor-wide | 4.40 | 23.6 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | neighbor-all | 4.26 | 23.6 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | v47 | 4.18 | 23.4 | 0.00 | 0 | 0/20 |
| equal-snappy-small-group | DuckDB | 4.87 | 21.0 | 0.00 | 0 | 0/20 |
| equal-snappy-small-group | neighbor-set | 5.61 | 34.0 | 0.00 | 0 | 0/20 |
| equal-snappy-small-group | neighbor-wide | 5.76 | 34.7 | 0.00 | 0 | 0/20 |
| equal-snappy-small-group | neighbor-all | 5.59 | 35.3 | 0.00 | 0 | 0/20 |
| equal-snappy-small-group | v47 | 5.60 | 33.7 | 0.00 | 0 | 0/20 |
| equal-snappy-border-exact | DuckDB | 6.15 | 28.6 | 0.00 | 0 | 0/20 |
| equal-snappy-border-exact | neighbor-set | 5.00 | 27.6 | 0.00 | 0 | 0/20 |
| equal-snappy-border-exact | neighbor-wide | 5.20 | 28.7 | 0.00 | 0 | 0/20 |
| equal-snappy-border-exact | neighbor-all | 5.45 | 30.1 | 0.00 | 0 | 0/20 |
| equal-snappy-border-exact | v47 | 5.80 | 32.8 | 0.00 | 0 | 0/20 |
| equal-snappy-border-group | DuckDB | 5.34 | 23.2 | 0.00 | 0 | 0/20 |
| equal-snappy-border-group | neighbor-set | 6.48 | 40.2 | 0.00 | 0 | 0/20 |
| equal-snappy-border-group | neighbor-wide | 6.62 | 41.8 | 0.00 | 0 | 0/20 |
| equal-snappy-border-group | neighbor-all | 6.68 | 41.6 | 0.00 | 0 | 0/20 |
| equal-snappy-border-group | v47 | 6.60 | 41.3 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | DuckDB | 6.05 | 29.7 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | neighbor-set | 5.55 | 28.5 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | neighbor-wide | 5.14 | 27.9 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | neighbor-all | 5.37 | 28.6 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | v47 | 5.73 | 29.6 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-group | DuckDB | 6.72 | 31.2 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-group | neighbor-set | 7.29 | 44.7 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-group | neighbor-wide | 7.42 | 45.3 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-group | neighbor-all | 7.29 | 46.0 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-group | v47 | 7.39 | 46.2 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | DuckDB | 13.30 | 67.6 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | neighbor-set | 8.89 | 48.2 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | neighbor-wide | 8.71 | 47.5 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | neighbor-all | 9.07 | 47.5 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | v47 | 9.09 | 46.6 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-group | DuckDB | 12.65 | 67.0 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-group | neighbor-set | 10.13 | 61.1 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-group | neighbor-wide | 10.52 | 61.7 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-group | neighbor-all | 10.19 | 61.8 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-group | v47 | 10.31 | 62.1 | 0.00 | 0 | 0/20 |

[neighbor48-a](neighbor48-a-stats.csv)
