### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 61.82 | 256.3 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | neighbor-set | 29.76 | 137.6 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | neighbor-wide | 28.57 | 133.4 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | neighbor-all | 28.90 | 134.1 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | v47 | 30.26 | 141.2 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | DuckDB | 35.33 | 147.0 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | neighbor-set | 13.58 | 61.7 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | neighbor-wide | 13.61 | 61.4 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | neighbor-all | 13.77 | 61.2 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | v47 | 13.58 | 61.0 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | DuckDB | 528.34 | 4022.6 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | neighbor-set | 320.54 | 2326.4 | 0.00 | 0 | 2/40 |
| Q6 distinct phrases | neighbor-wide | 330.14 | 2417.9 | 0.00 | 0 | 1/40 |
| Q6 distinct phrases | neighbor-all | 303.72 | 2178.3 | 0.00 | 0 | 1/40 |
| Q6 distinct phrases | v47 | 298.17 | 2155.0 | 0.00 | 0 | 1/40 |
| Q13 phrase ranking | DuckDB | 513.17 | 3933.7 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | neighbor-set | 335.23 | 2454.0 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | neighbor-wide | 313.93 | 2246.0 | 0.00 | 0 | 1/40 |
| Q13 phrase ranking | neighbor-all | 333.04 | 2410.5 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | v47 | 311.58 | 2280.4 | 0.00 | 0 | 1/40 |
| phrases8 | DuckDB | 42.75 | 272.8 | 0.00 | 0 | 0/40 |
| phrases8 | neighbor-set | 31.11 | 169.1 | 0.00 | 0 | 0/40 |
| phrases8 | neighbor-wide | 31.07 | 173.0 | 0.00 | 0 | 0/40 |
| phrases8 | neighbor-all | 31.03 | 169.9 | 0.00 | 0 | 0/40 |
| phrases8 | v47 | 30.89 | 168.4 | 0.00 | 0 | 0/40 |
| top8 | DuckDB | 44.86 | 288.6 | 0.00 | 0 | 0/40 |
| top8 | neighbor-set | 35.90 | 179.0 | 0.00 | 0 | 0/40 |
| top8 | neighbor-wide | 36.06 | 183.3 | 0.00 | 0 | 0/40 |
| top8 | neighbor-all | 35.22 | 185.8 | 0.00 | 0 | 0/40 |
| top8 | v47 | 36.66 | 186.4 | 0.00 | 0 | 0/40 |
| exact-Title-8 | DuckDB | 211.34 | 1412.7 | 0.00 | 0 | 0/40 |
| exact-Title-8 | neighbor-set | 140.94 | 899.7 | 0.00 | 0 | 0/40 |
| exact-Title-8 | neighbor-wide | 140.48 | 883.7 | 0.00 | 0 | 0/40 |
| exact-Title-8 | neighbor-all | 146.64 | 910.4 | 0.00 | 0 | 0/40 |
| exact-Title-8 | v47 | 152.59 | 911.2 | 0.00 | 0 | 0/40 |
| exact-URL-8 | DuckDB | 170.11 | 1173.1 | 0.00 | 0 | 0/40 |
| exact-URL-8 | neighbor-set | 117.72 | 700.4 | 0.00 | 0 | 0/40 |
| exact-URL-8 | neighbor-wide | 127.71 | 780.3 | 0.00 | 0 | 0/40 |
| exact-URL-8 | neighbor-all | 126.21 | 782.2 | 0.00 | 0 | 0/40 |
| exact-URL-8 | v47 | 131.37 | 819.8 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | DuckDB | 181.21 | 1241.7 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | neighbor-set | 126.86 | 776.8 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | neighbor-wide | 134.12 | 833.5 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | neighbor-all | 127.11 | 763.6 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | v47 | 136.28 | 828.4 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | DuckDB | 6.91 | 29.6 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | neighbor-set | 1.74 | 6.3 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | neighbor-wide | 1.72 | 6.3 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | neighbor-all | 1.68 | 6.4 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | v47 | 1.65 | 6.3 | 0.00 | 0 | 0/40 |
| self-hot-exact | DuckDB | 21.78 | 132.5 | 0.00 | 0 | 0/40 |
| self-hot-exact | neighbor-set | 7.91 | 47.4 | 0.00 | 0 | 0/40 |
| self-hot-exact | neighbor-wide | 10.43 | 67.8 | 0.00 | 0 | 0/40 |
| self-hot-exact | neighbor-all | 7.74 | 48.6 | 0.00 | 0 | 0/40 |
| self-hot-exact | v47 | 10.17 | 64.6 | 0.00 | 0 | 0/40 |
| self-hot-group | DuckDB | 21.45 | 137.3 | 0.00 | 0 | 0/40 |
| self-hot-group | neighbor-set | 15.01 | 103.5 | 0.00 | 0 | 0/40 |
| self-hot-group | neighbor-wide | 15.33 | 106.1 | 0.00 | 0 | 0/40 |
| self-hot-group | neighbor-all | 9.64 | 61.6 | 0.00 | 0 | 0/40 |
| self-hot-group | v47 | 14.65 | 102.2 | 0.00 | 0 | 0/40 |
| self-many-exact | DuckDB | 47.09 | 318.5 | 0.00 | 0 | 0/40 |
| self-many-exact | neighbor-set | 39.83 | 272.9 | 0.00 | 0 | 0/40 |
| self-many-exact | neighbor-wide | 40.14 | 280.1 | 0.00 | 0 | 0/40 |
| self-many-exact | neighbor-all | 38.08 | 262.6 | 0.00 | 0 | 0/40 |
| self-many-exact | v47 | 34.78 | 241.7 | 0.00 | 0 | 0/40 |
| self-many-group | DuckDB | 55.06 | 376.6 | 0.00 | 0 | 0/40 |
| self-many-group | neighbor-set | 56.86 | 394.5 | 0.00 | 0 | 0/40 |
| self-many-group | neighbor-wide | 56.75 | 385.5 | 0.00 | 0 | 0/40 |
| self-many-group | neighbor-all | 62.58 | 432.9 | 0.00 | 0 | 0/40 |
| self-many-group | v47 | 54.18 | 369.6 | 0.00 | 0 | 1/40 |
| self-spread-exact | DuckDB | 19.83 | 121.9 | 0.00 | 0 | 0/40 |
| self-spread-exact | neighbor-set | 12.81 | 84.5 | 0.00 | 0 | 0/40 |
| self-spread-exact | neighbor-wide | 10.16 | 64.3 | 0.00 | 0 | 0/40 |
| self-spread-exact | neighbor-all | 13.57 | 87.5 | 0.00 | 0 | 0/40 |
| self-spread-exact | v47 | 9.70 | 60.9 | 0.00 | 0 | 0/40 |
| self-spread-group | DuckDB | 22.46 | 142.8 | 0.00 | 0 | 0/40 |
| self-spread-group | neighbor-set | 14.62 | 100.3 | 0.00 | 0 | 0/40 |
| self-spread-group | neighbor-wide | 15.02 | 104.6 | 0.00 | 0 | 0/40 |
| self-spread-group | neighbor-all | 17.95 | 124.9 | 0.00 | 0 | 0/40 |
| self-spread-group | v47 | 13.88 | 96.5 | 0.00 | 0 | 0/40 |
| self-dict-exact | DuckDB | 5.80 | 29.3 | 0.00 | 0 | 0/40 |
| self-dict-exact | neighbor-set | 2.72 | 14.2 | 0.00 | 0 | 0/40 |
| self-dict-exact | neighbor-wide | 2.72 | 14.0 | 0.00 | 0 | 0/40 |
| self-dict-exact | neighbor-all | 2.73 | 14.2 | 0.00 | 0 | 0/40 |
| self-dict-exact | v47 | 2.84 | 13.8 | 0.00 | 0 | 0/40 |
| self-dict-group | DuckDB | 6.48 | 33.1 | 0.00 | 0 | 0/40 |
| self-dict-group | neighbor-set | 4.36 | 27.7 | 0.00 | 0 | 0/40 |
| self-dict-group | neighbor-wide | 4.28 | 26.8 | 0.00 | 0 | 0/40 |
| self-dict-group | neighbor-all | 4.22 | 26.2 | 0.00 | 0 | 0/40 |
| self-dict-group | v47 | 4.28 | 27.3 | 0.00 | 0 | 0/40 |
| short-collisions-exact | DuckDB | 3.95 | 14.0 | 0.00 | 0 | 0/40 |
| short-collisions-exact | neighbor-set | 4.12 | 17.7 | 0.00 | 0 | 0/40 |
| short-collisions-exact | neighbor-wide | 4.13 | 17.8 | 0.00 | 0 | 0/40 |
| short-collisions-exact | neighbor-all | 4.09 | 17.9 | 0.00 | 0 | 0/40 |
| short-collisions-exact | v47 | 4.13 | 18.3 | 0.00 | 0 | 0/40 |
| short-variable-exact | DuckDB | 5.76 | 23.7 | 0.00 | 0 | 0/40 |
| short-variable-exact | neighbor-set | 4.93 | 27.0 | 0.00 | 0 | 0/40 |
| short-variable-exact | neighbor-wide | 4.88 | 26.6 | 0.00 | 0 | 0/40 |
| short-variable-exact | neighbor-all | 5.16 | 29.0 | 0.00 | 0 | 0/40 |
| short-variable-exact | v47 | 4.89 | 27.1 | 0.00 | 0 | 0/40 |
| short-be3-exact | DuckDB | 4.27 | 16.9 | 0.00 | 0 | 0/40 |
| short-be3-exact | neighbor-set | 2.02 | 9.4 | 0.00 | 0 | 0/40 |
| short-be3-exact | neighbor-wide | 2.04 | 9.4 | 0.00 | 0 | 0/40 |
| short-be3-exact | neighbor-all | 2.03 | 9.2 | 0.00 | 0 | 0/40 |
| short-be3-exact | v47 | 2.09 | 9.2 | 0.00 | 0 | 0/40 |
| short-digits-exact | DuckDB | 4.69 | 17.8 | 0.00 | 0 | 0/40 |
| short-digits-exact | neighbor-set | 3.20 | 16.7 | 0.00 | 0 | 0/40 |
| short-digits-exact | neighbor-wide | 3.40 | 18.5 | 0.00 | 0 | 0/40 |
| short-digits-exact | neighbor-all | 3.21 | 16.3 | 0.00 | 0 | 0/40 |
| short-digits-exact | v47 | 3.31 | 17.1 | 0.00 | 0 | 0/40 |
| large-4-exact | DuckDB | 45.79 | 316.2 | 0.00 | 0 | 0/40 |
| large-4-exact | neighbor-set | 62.47 | 402.7 | 0.00 | 0 | 0/40 |
| large-4-exact | neighbor-wide | 59.69 | 390.4 | 0.00 | 0 | 0/40 |
| large-4-exact | neighbor-all | 64.68 | 426.4 | 0.00 | 0 | 0/40 |
| large-4-exact | v47 | 62.89 | 401.5 | 0.00 | 0 | 0/40 |
| large-17-group | DuckDB | 281.54 | 2168.3 | 0.00 | 0 | 0/40 |
| large-17-group | neighbor-set | 470.09 | 3358.9 | 0.00 | 0 | 0/40 |
| large-17-group | neighbor-wide | 457.92 | 3393.0 | 0.00 | 0 | 0/40 |
| large-17-group | neighbor-all | 489.60 | 3574.7 | 0.00 | 0 | 0/40 |
| large-17-group | v47 | 478.25 | 3465.8 | 0.00 | 0 | 0/40 |
| large-27-exact | DuckDB | 436.01 | 3371.8 | 0.00 | 0 | 0/40 |
| large-27-exact | neighbor-set | 1010.54 | 7628.3 | 0.00 | 0 | 0/40 |
| large-27-exact | neighbor-wide | 1004.66 | 7580.7 | 0.00 | 0 | 0/40 |
| large-27-exact | neighbor-all | 1110.63 | 8417.0 | 0.00 | 0 | 0/40 |
| large-27-exact | v47 | 1047.66 | 7894.0 | 0.00 | 0 | 0/40 |
| report-Q14-8 | DuckDB | 83.50 | 564.0 | 0.00 | 0 | 0/40 |
| report-Q14-8 | neighbor-set | 49.24 | 255.8 | 0.00 | 0 | 0/40 |
| report-Q14-8 | neighbor-wide | 48.00 | 251.7 | 0.00 | 0 | 0/40 |
| report-Q14-8 | neighbor-all | 48.15 | 257.5 | 0.00 | 0 | 0/40 |
| report-Q14-8 | v47 | 49.73 | 259.6 | 0.00 | 0 | 0/40 |
| report-Q15-8 | DuckDB | 61.99 | 415.8 | 0.00 | 0 | 0/40 |
| report-Q15-8 | neighbor-set | 51.56 | 279.1 | 0.00 | 0 | 0/40 |
| report-Q15-8 | neighbor-wide | 51.84 | 277.1 | 0.00 | 0 | 0/40 |
| report-Q15-8 | neighbor-all | 52.72 | 284.2 | 0.00 | 0 | 0/40 |
| report-Q15-8 | v47 | 50.23 | 271.5 | 0.00 | 0 | 0/40 |
| equal-none-small-exact | DuckDB | 4.10 | 17.5 | 0.00 | 0 | 0/40 |
| equal-none-small-exact | neighbor-set | 4.06 | 23.1 | 0.00 | 0 | 0/40 |
| equal-none-small-exact | neighbor-wide | 4.01 | 22.2 | 0.00 | 0 | 0/40 |
| equal-none-small-exact | neighbor-all | 4.07 | 22.5 | 0.00 | 0 | 0/40 |
| equal-none-small-exact | v47 | 3.95 | 21.9 | 0.00 | 0 | 0/40 |
| equal-none-small-group | DuckDB | 4.80 | 20.2 | 0.00 | 0 | 0/40 |
| equal-none-small-group | neighbor-set | 5.68 | 33.4 | 0.00 | 0 | 0/40 |
| equal-none-small-group | neighbor-wide | 5.60 | 33.4 | 0.00 | 0 | 0/40 |
| equal-none-small-group | neighbor-all | 5.54 | 33.2 | 0.00 | 0 | 0/40 |
| equal-none-small-group | v47 | 5.51 | 32.9 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | DuckDB | 5.15 | 22.0 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | neighbor-set | 4.44 | 24.6 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | neighbor-wide | 4.39 | 24.6 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | neighbor-all | 4.38 | 24.3 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | v47 | 4.26 | 23.1 | 0.00 | 0 | 0/40 |
| equal-none-border-group | DuckDB | 5.51 | 24.5 | 0.00 | 0 | 0/40 |
| equal-none-border-group | neighbor-set | 6.71 | 40.4 | 0.00 | 0 | 0/40 |
| equal-none-border-group | neighbor-wide | 6.77 | 41.6 | 0.00 | 0 | 0/40 |
| equal-none-border-group | neighbor-all | 6.70 | 40.2 | 0.00 | 0 | 0/40 |
| equal-none-border-group | v47 | 6.79 | 40.9 | 0.00 | 0 | 0/40 |
| equal-none-medium-exact | DuckDB | 6.30 | 31.0 | 0.00 | 0 | 0/40 |
| equal-none-medium-exact | neighbor-set | 5.12 | 28.2 | 0.00 | 0 | 0/40 |
| equal-none-medium-exact | neighbor-wide | 5.14 | 28.6 | 0.00 | 0 | 0/40 |
| equal-none-medium-exact | neighbor-all | 5.05 | 28.1 | 0.00 | 0 | 0/40 |
| equal-none-medium-exact | v47 | 5.01 | 27.6 | 0.00 | 0 | 0/40 |
| equal-none-medium-group | DuckDB | 6.68 | 31.9 | 0.00 | 0 | 0/40 |
| equal-none-medium-group | neighbor-set | 7.33 | 45.1 | 0.00 | 0 | 0/40 |
| equal-none-medium-group | neighbor-wide | 7.20 | 44.5 | 0.00 | 0 | 0/40 |
| equal-none-medium-group | neighbor-all | 7.19 | 44.4 | 0.00 | 0 | 0/40 |
| equal-none-medium-group | v47 | 7.34 | 45.5 | 0.00 | 0 | 0/40 |
| equal-none-longer-exact | DuckDB | 11.83 | 61.1 | 0.00 | 0 | 0/40 |
| equal-none-longer-exact | neighbor-set | 8.35 | 43.8 | 0.00 | 0 | 0/40 |
| equal-none-longer-exact | neighbor-wide | 7.83 | 43.7 | 0.00 | 0 | 0/40 |
| equal-none-longer-exact | neighbor-all | 8.05 | 44.2 | 0.00 | 0 | 0/40 |
| equal-none-longer-exact | v47 | 8.12 | 43.6 | 0.00 | 0 | 0/40 |
| equal-none-longer-group | DuckDB | 11.72 | 61.0 | 0.00 | 0 | 0/40 |
| equal-none-longer-group | neighbor-set | 9.47 | 57.7 | 0.00 | 0 | 0/40 |
| equal-none-longer-group | neighbor-wide | 9.69 | 58.4 | 0.00 | 0 | 0/40 |
| equal-none-longer-group | neighbor-all | 9.49 | 57.7 | 0.00 | 0 | 0/40 |
| equal-none-longer-group | v47 | 9.39 | 57.9 | 0.00 | 0 | 0/40 |
| equal-snappy-small-exact | DuckDB | 4.47 | 18.9 | 0.00 | 0 | 0/40 |
| equal-snappy-small-exact | neighbor-set | 4.32 | 24.6 | 0.00 | 0 | 0/40 |
| equal-snappy-small-exact | neighbor-wide | 4.56 | 25.4 | 0.00 | 0 | 0/40 |
| equal-snappy-small-exact | neighbor-all | 4.45 | 25.2 | 0.00 | 0 | 0/40 |
| equal-snappy-small-exact | v47 | 4.32 | 24.9 | 0.00 | 0 | 0/40 |
| equal-snappy-small-group | DuckDB | 4.72 | 20.8 | 0.00 | 0 | 0/40 |
| equal-snappy-small-group | neighbor-set | 5.51 | 33.7 | 0.00 | 0 | 0/40 |
| equal-snappy-small-group | neighbor-wide | 5.57 | 34.3 | 0.00 | 0 | 0/40 |
| equal-snappy-small-group | neighbor-all | 5.56 | 34.6 | 0.00 | 0 | 0/40 |
| equal-snappy-small-group | v47 | 5.57 | 33.9 | 0.00 | 0 | 0/40 |
| equal-snappy-border-exact | DuckDB | 5.41 | 23.6 | 0.00 | 0 | 0/40 |
| equal-snappy-border-exact | neighbor-set | 4.81 | 26.1 | 0.00 | 0 | 0/40 |
| equal-snappy-border-exact | neighbor-wide | 4.58 | 25.5 | 0.00 | 0 | 0/40 |
| equal-snappy-border-exact | neighbor-all | 4.82 | 25.8 | 0.00 | 0 | 0/40 |
| equal-snappy-border-exact | v47 | 4.72 | 25.0 | 0.00 | 0 | 0/40 |
| equal-snappy-border-group | DuckDB | 5.24 | 23.1 | 0.00 | 0 | 0/40 |
| equal-snappy-border-group | neighbor-set | 6.50 | 40.3 | 0.00 | 0 | 0/40 |
| equal-snappy-border-group | neighbor-wide | 6.58 | 40.9 | 0.00 | 0 | 0/40 |
| equal-snappy-border-group | neighbor-all | 6.68 | 41.1 | 0.00 | 0 | 0/40 |
| equal-snappy-border-group | v47 | 6.64 | 41.3 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-exact | DuckDB | 6.02 | 29.3 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-exact | neighbor-set | 5.28 | 28.3 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-exact | neighbor-wide | 5.21 | 28.2 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-exact | neighbor-all | 5.31 | 29.1 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-exact | v47 | 5.39 | 28.6 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-group | DuckDB | 6.58 | 30.6 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-group | neighbor-set | 7.28 | 44.7 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-group | neighbor-wide | 7.48 | 45.7 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-group | neighbor-all | 7.36 | 46.0 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-group | v47 | 7.29 | 45.4 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | DuckDB | 11.86 | 61.2 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | neighbor-set | 8.44 | 46.7 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | neighbor-wide | 8.31 | 46.9 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | neighbor-all | 8.68 | 46.0 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | v47 | 8.59 | 45.4 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-group | DuckDB | 11.89 | 64.4 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-group | neighbor-set | 10.09 | 61.8 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-group | neighbor-wide | 10.36 | 62.0 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-group | neighbor-all | 10.32 | 61.8 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-group | v47 | 10.28 | 61.4 | 0.00 | 0 | 0/40 |

[neighbor48-a](neighbor48-a-stats.csv) · [neighbor48-b](neighbor48-b-stats.csv)
