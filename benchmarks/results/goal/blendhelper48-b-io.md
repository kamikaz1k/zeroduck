### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 60.15 | 243.2 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | direct-lend | 28.78 | 131.9 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | lend-fixed | 30.71 | 139.4 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | direct-index-next | 29.20 | 139.1 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v47 | 30.43 | 142.3 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | DuckDB | 40.18 | 179.1 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | direct-lend | 16.50 | 73.3 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | lend-fixed | 15.46 | 72.3 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | direct-index-next | 16.20 | 73.4 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | v47 | 15.84 | 70.3 | 0.00 | 0 | 0/20 |
| Q5 distinct users | DuckDB | 341.47 | 2613.7 | 0.00 | 0 | 0/20 |
| Q5 distinct users | direct-lend | 122.73 | 838.4 | 0.00 | 0 | 0/20 |
| Q5 distinct users | lend-fixed | 120.93 | 825.3 | 0.00 | 0 | 0/20 |
| Q5 distinct users | direct-index-next | 134.78 | 923.4 | 0.00 | 0 | 0/20 |
| Q5 distinct users | v47 | 119.44 | 813.9 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 420.53 | 3235.6 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | direct-lend | 275.67 | 2008.3 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | lend-fixed | 262.18 | 1905.6 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | direct-index-next | 257.74 | 1886.3 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v47 | 280.81 | 2041.3 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | DuckDB | 476.63 | 3676.0 | 0.00 | 0 | 1/20 |
| Q13 phrase ranking | direct-lend | 268.50 | 1921.8 | 0.00 | 0 | 1/20 |
| Q13 phrase ranking | lend-fixed | 324.63 | 2390.3 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | direct-index-next | 272.78 | 1944.5 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | v47 | 270.97 | 1988.5 | 0.00 | 0 | 1/20 |
| pairs-taxi | DuckDB | 101.83 | 775.7 | 0.00 | 0 | 0/20 |
| pairs-taxi | direct-lend | 178.23 | 1142.5 | 0.00 | 0 | 0/20 |
| pairs-taxi | lend-fixed | 178.05 | 1142.6 | 0.00 | 0 | 0/20 |
| pairs-taxi | direct-index-next | 186.34 | 1226.3 | 0.00 | 0 | 0/20 |
| pairs-taxi | v47 | 176.30 | 1114.7 | 0.00 | 0 | 0/20 |
| pairs-shuffled | DuckDB | 32.23 | 218.6 | 0.00 | 0 | 0/20 |
| pairs-shuffled | direct-lend | 22.35 | 137.2 | 0.00 | 0 | 0/20 |
| pairs-shuffled | lend-fixed | 23.66 | 140.0 | 0.00 | 0 | 0/20 |
| pairs-shuffled | direct-index-next | 24.02 | 139.4 | 0.00 | 0 | 0/20 |
| pairs-shuffled | v47 | 23.90 | 140.4 | 0.00 | 0 | 0/20 |
| large-17-exact | DuckDB | 197.04 | 1513.6 | 0.00 | 0 | 0/20 |
| large-17-exact | direct-lend | 334.82 | 2430.1 | 0.00 | 0 | 0/20 |
| large-17-exact | lend-fixed | 388.44 | 2746.7 | 0.00 | 0 | 0/20 |
| large-17-exact | direct-index-next | 314.75 | 2271.9 | 0.00 | 0 | 0/20 |
| large-17-exact | v47 | 372.37 | 2681.8 | 0.00 | 0 | 0/20 |
| large-4-exact | DuckDB | 40.03 | 283.1 | 0.00 | 0 | 0/20 |
| large-4-exact | direct-lend | 51.08 | 347.0 | 0.00 | 0 | 0/20 |
| large-4-exact | lend-fixed | 50.72 | 340.3 | 0.00 | 0 | 0/20 |
| large-4-exact | direct-index-next | 53.44 | 348.2 | 0.00 | 0 | 0/20 |
| large-4-exact | v47 | 54.62 | 348.0 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | DuckDB | 10.94 | 58.0 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | direct-lend | 7.86 | 45.4 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | lend-fixed | 7.40 | 42.6 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | direct-index-next | 7.41 | 42.8 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | v47 | 7.44 | 43.2 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | DuckDB | 5.03 | 22.6 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | direct-lend | 4.22 | 23.1 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | lend-fixed | 4.14 | 22.4 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | direct-index-next | 4.94 | 24.9 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | v47 | 4.12 | 21.7 | 0.00 | 0 | 0/20 |
| short-collisions-exact | DuckDB | 3.18 | 10.8 | 0.00 | 0 | 0/20 |
| short-collisions-exact | direct-lend | 2.52 | 15.5 | 0.00 | 0 | 0/20 |
| short-collisions-exact | lend-fixed | 2.50 | 15.4 | 0.00 | 0 | 0/20 |
| short-collisions-exact | direct-index-next | 2.48 | 15.4 | 0.00 | 0 | 0/20 |
| short-collisions-exact | v47 | 2.55 | 15.5 | 0.00 | 0 | 0/20 |
| short-variable-exact | DuckDB | 4.39 | 18.4 | 0.00 | 0 | 0/20 |
| short-variable-exact | direct-lend | 3.93 | 22.3 | 0.00 | 0 | 0/20 |
| short-variable-exact | lend-fixed | 3.86 | 21.3 | 0.00 | 0 | 0/20 |
| short-variable-exact | direct-index-next | 3.75 | 22.5 | 0.00 | 0 | 0/20 |
| short-variable-exact | v47 | 4.03 | 23.2 | 0.00 | 0 | 0/20 |
| self-dict-exact | DuckDB | 5.01 | 25.6 | 0.00 | 0 | 0/20 |
| self-dict-exact | direct-lend | 2.55 | 12.5 | 0.00 | 0 | 0/20 |
| self-dict-exact | lend-fixed | 2.18 | 12.4 | 0.00 | 0 | 0/20 |
| self-dict-exact | direct-index-next | 2.18 | 12.4 | 0.00 | 0 | 0/20 |
| self-dict-exact | v47 | 2.21 | 12.4 | 0.00 | 0 | 0/20 |
| self-spread-exact | DuckDB | 20.39 | 126.4 | 0.00 | 0 | 0/20 |
| self-spread-exact | direct-lend | 10.36 | 65.0 | 0.00 | 0 | 0/20 |
| self-spread-exact | lend-fixed | 9.32 | 59.2 | 0.00 | 0 | 0/20 |
| self-spread-exact | direct-index-next | 10.37 | 65.0 | 0.00 | 0 | 0/20 |
| self-spread-exact | v47 | 9.97 | 61.4 | 0.00 | 0 | 0/20 |
| self-hot-exact | DuckDB | 20.44 | 130.3 | 0.00 | 0 | 0/20 |
| self-hot-exact | direct-lend | 11.12 | 68.6 | 0.00 | 0 | 0/20 |
| self-hot-exact | lend-fixed | 9.46 | 59.6 | 0.00 | 0 | 0/20 |
| self-hot-exact | direct-index-next | 11.94 | 79.1 | 0.00 | 0 | 0/20 |
| self-hot-exact | v47 | 10.05 | 61.6 | 0.00 | 0 | 0/20 |
| self-many-exact | DuckDB | 42.30 | 289.1 | 0.00 | 0 | 0/20 |
| self-many-exact | direct-lend | 33.71 | 235.6 | 0.00 | 0 | 0/20 |
| self-many-exact | lend-fixed | 32.18 | 229.4 | 0.00 | 0 | 0/20 |
| self-many-exact | direct-index-next | 34.57 | 242.0 | 0.00 | 0 | 0/20 |
| self-many-exact | v47 | 33.01 | 224.1 | 0.00 | 0 | 0/20 |
| exact-SearchPhrase-8 | DuckDB | 37.95 | 243.0 | 0.00 | 0 | 0/20 |
| exact-SearchPhrase-8 | direct-lend | 25.83 | 154.7 | 0.00 | 0 | 0/20 |
| exact-SearchPhrase-8 | lend-fixed | 25.04 | 153.9 | 0.00 | 0 | 0/20 |
| exact-SearchPhrase-8 | direct-index-next | 29.14 | 153.6 | 0.00 | 0 | 0/20 |
| exact-SearchPhrase-8 | v47 | 29.06 | 154.8 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | DuckDB | 5.32 | 23.7 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | direct-lend | 1.28 | 5.3 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | lend-fixed | 1.25 | 5.3 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | direct-index-next | 1.31 | 5.3 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | v47 | 1.32 | 5.4 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | DuckDB | 161.57 | 1141.0 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | direct-lend | 117.55 | 788.1 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | lend-fixed | 102.60 | 679.2 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | direct-index-next | 124.93 | 736.4 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | v47 | 113.05 | 671.8 | 0.00 | 0 | 0/20 |
| exact-Title-8 | DuckDB | 173.74 | 1142.4 | 0.00 | 0 | 0/20 |
| exact-Title-8 | direct-lend | 111.56 | 762.9 | 0.00 | 0 | 0/20 |
| exact-Title-8 | lend-fixed | 110.14 | 738.7 | 0.00 | 0 | 0/20 |
| exact-Title-8 | direct-index-next | 123.95 | 746.7 | 0.00 | 0 | 0/20 |
| exact-Title-8 | v47 | 122.89 | 742.0 | 0.00 | 0 | 0/20 |
| exact-URL-8 | DuckDB | 173.24 | 1199.4 | 0.00 | 0 | 0/20 |
| exact-URL-8 | direct-lend | 107.45 | 727.4 | 0.00 | 0 | 0/20 |
| exact-URL-8 | lend-fixed | 110.11 | 744.6 | 0.00 | 0 | 0/20 |
| exact-URL-8 | direct-index-next | 117.68 | 721.9 | 0.00 | 0 | 0/20 |
| exact-URL-8 | v47 | 117.67 | 698.1 | 0.00 | 0 | 0/20 |
| phrases8 | DuckDB | 38.84 | 245.2 | 0.00 | 0 | 0/20 |
| phrases8 | direct-lend | 26.19 | 158.6 | 0.00 | 0 | 0/20 |
| phrases8 | lend-fixed | 26.24 | 161.3 | 0.00 | 0 | 0/20 |
| phrases8 | direct-index-next | 29.77 | 155.9 | 0.00 | 0 | 0/20 |
| phrases8 | v47 | 29.56 | 153.0 | 0.00 | 0 | 0/20 |
| report-Q15-100 | DuckDB | 600.57 | 4619.2 | 0.00 | 0 | 1/20 |
| report-Q15-100 | direct-lend | 344.62 | 2514.8 | 0.00 | 0 | 1/20 |
| report-Q15-100 | lend-fixed | 388.75 | 2866.5 | 0.00 | 0 | 0/20 |
| report-Q15-100 | direct-index-next | 368.85 | 2681.5 | 0.00 | 0 | 2/20 |
| report-Q15-100 | v47 | 399.29 | 2886.5 | 0.00 | 0 | 1/20 |
| report-Q14-100 | DuckDB | 920.48 | 7122.5 | 11.04 | 0 | 17/20 |
| report-Q14-100 | direct-lend | 382.65 | 2743.4 | 0.00 | 0 | 0/20 |
| report-Q14-100 | lend-fixed | 438.49 | 3130.1 | 0.00 | 0 | 0/20 |
| report-Q14-100 | direct-index-next | 409.49 | 2991.3 | 0.00 | 0 | 0/20 |
| report-Q14-100 | v47 | 435.13 | 3161.3 | 0.00 | 0 | 0/20 |
| report-Q11-100 | DuckDB | 129.94 | 983.4 | 0.00 | 0 | 0/20 |
| report-Q11-100 | direct-lend | 54.37 | 377.0 | 0.00 | 0 | 0/20 |
| report-Q11-100 | lend-fixed | 55.50 | 393.8 | 0.00 | 0 | 0/20 |
| report-Q11-100 | direct-index-next | 57.83 | 386.8 | 0.00 | 0 | 0/20 |
| report-Q11-100 | v47 | 53.98 | 384.4 | 0.00 | 0 | 0/20 |
| report-Q9-100 | DuckDB | 429.19 | 3334.8 | 0.00 | 0 | 0/20 |
| report-Q9-100 | direct-lend | 206.21 | 1381.7 | 0.00 | 0 | 0/20 |
| report-Q9-100 | lend-fixed | 214.11 | 1429.8 | 0.00 | 0 | 0/20 |
| report-Q9-100 | direct-index-next | 215.97 | 1457.6 | 0.00 | 0 | 0/20 |
| report-Q9-100 | v47 | 221.62 | 1481.1 | 0.00 | 0 | 0/20 |

[blendhelper48-b](blendhelper48-b-stats.csv)
