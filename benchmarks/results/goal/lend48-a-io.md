### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 61.64 | 244.2 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | lend-one | 28.49 | 130.6 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | lend-pages | 27.50 | 127.5 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | lend-soon | 28.82 | 126.4 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v47 | 27.16 | 123.1 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | DuckDB | 36.94 | 156.6 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | lend-one | 13.79 | 63.2 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | lend-pages | 13.85 | 63.1 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | lend-soon | 14.60 | 66.0 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | v47 | 14.41 | 64.0 | 0.00 | 0 | 0/20 |
| Q5 distinct users | DuckDB | 340.91 | 2620.0 | 0.00 | 0 | 0/20 |
| Q5 distinct users | lend-one | 108.00 | 740.2 | 0.00 | 0 | 0/20 |
| Q5 distinct users | lend-pages | 109.96 | 756.9 | 0.00 | 0 | 0/20 |
| Q5 distinct users | lend-soon | 115.50 | 791.5 | 0.00 | 0 | 0/20 |
| Q5 distinct users | v47 | 110.41 | 759.6 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 438.75 | 3340.8 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | lend-one | 270.62 | 1956.8 | 0.00 | 0 | 3/20 |
| Q6 distinct phrases | lend-pages | 308.46 | 2248.3 | 0.00 | 0 | 4/20 |
| Q6 distinct phrases | lend-soon | 288.89 | 2108.0 | 0.00 | 0 | 2/20 |
| Q6 distinct phrases | v47 | 302.32 | 2207.2 | 0.00 | 0 | 1/20 |
| Q13 phrase ranking | DuckDB | 489.10 | 3748.5 | 0.00 | 0 | 1/20 |
| Q13 phrase ranking | lend-one | 314.12 | 2270.0 | 0.00 | 0 | 1/20 |
| Q13 phrase ranking | lend-pages | 276.10 | 1996.6 | 0.00 | 0 | 1/20 |
| Q13 phrase ranking | lend-soon | 311.14 | 2282.8 | 0.00 | 0 | 1/20 |
| Q13 phrase ranking | v47 | 318.95 | 2278.6 | 0.00 | 0 | 0/20 |
| phrases8 | DuckDB | 37.81 | 236.1 | 0.00 | 0 | 0/20 |
| phrases8 | lend-one | 25.36 | 155.0 | 0.00 | 0 | 0/20 |
| phrases8 | lend-pages | 26.13 | 158.3 | 0.00 | 0 | 0/20 |
| phrases8 | lend-soon | 25.81 | 154.6 | 0.00 | 0 | 0/20 |
| phrases8 | v47 | 28.77 | 152.1 | 0.00 | 0 | 0/20 |
| exact-SearchPhrase-8 | DuckDB | 38.48 | 234.3 | 0.00 | 0 | 0/20 |
| exact-SearchPhrase-8 | lend-one | 27.59 | 170.6 | 0.00 | 0 | 1/20 |
| exact-SearchPhrase-8 | lend-pages | 25.15 | 154.7 | 0.00 | 0 | 0/20 |
| exact-SearchPhrase-8 | lend-soon | 24.96 | 155.9 | 0.00 | 0 | 0/20 |
| exact-SearchPhrase-8 | v47 | 29.13 | 153.8 | 0.00 | 0 | 0/20 |
| exact-URL-8 | DuckDB | 153.77 | 1058.4 | 0.00 | 0 | 0/20 |
| exact-URL-8 | lend-one | 112.81 | 742.8 | 0.00 | 0 | 0/20 |
| exact-URL-8 | lend-pages | 101.81 | 706.8 | 0.00 | 0 | 0/20 |
| exact-URL-8 | lend-soon | 97.50 | 664.4 | 0.00 | 0 | 0/20 |
| exact-URL-8 | v47 | 110.24 | 655.3 | 0.00 | 0 | 0/20 |
| exact-Title-8 | DuckDB | 190.29 | 1283.5 | 0.00 | 0 | 0/20 |
| exact-Title-8 | lend-one | 118.62 | 801.6 | 0.00 | 0 | 0/20 |
| exact-Title-8 | lend-pages | 112.25 | 790.4 | 0.00 | 0 | 0/20 |
| exact-Title-8 | lend-soon | 108.20 | 769.6 | 0.00 | 0 | 0/20 |
| exact-Title-8 | v47 | 129.85 | 755.1 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | DuckDB | 158.71 | 1103.1 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | lend-one | 108.07 | 706.7 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | lend-pages | 108.74 | 737.6 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | lend-soon | 109.82 | 750.0 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | v47 | 117.85 | 687.3 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | DuckDB | 5.75 | 24.8 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | lend-one | 1.43 | 5.7 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | lend-pages | 1.49 | 5.8 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | lend-soon | 1.43 | 5.7 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | v47 | 1.39 | 5.7 | 0.00 | 0 | 0/20 |
| self-many-exact | DuckDB | 40.49 | 268.7 | 0.00 | 0 | 0/20 |
| self-many-exact | lend-one | 30.19 | 206.5 | 0.00 | 0 | 0/20 |
| self-many-exact | lend-pages | 30.23 | 204.6 | 0.00 | 0 | 0/20 |
| self-many-exact | lend-soon | 30.95 | 203.9 | 0.00 | 0 | 0/20 |
| self-many-exact | v47 | 32.10 | 221.4 | 0.00 | 0 | 0/20 |
| self-hot-exact | DuckDB | 17.39 | 112.0 | 0.00 | 0 | 0/20 |
| self-hot-exact | lend-one | 8.66 | 54.8 | 0.00 | 0 | 0/20 |
| self-hot-exact | lend-pages | 8.69 | 55.1 | 0.00 | 0 | 0/20 |
| self-hot-exact | lend-soon | 8.78 | 55.3 | 0.00 | 0 | 0/20 |
| self-hot-exact | v47 | 8.70 | 55.0 | 0.00 | 0 | 0/20 |
| short-variable-exact | DuckDB | 4.21 | 18.2 | 0.00 | 0 | 0/20 |
| short-variable-exact | lend-one | 3.58 | 21.7 | 0.00 | 0 | 0/20 |
| short-variable-exact | lend-pages | 3.77 | 22.7 | 0.00 | 0 | 0/20 |
| short-variable-exact | lend-soon | 3.73 | 20.8 | 0.00 | 0 | 0/20 |
| short-variable-exact | v47 | 3.67 | 22.0 | 0.00 | 0 | 0/20 |
| short-collisions-exact | DuckDB | 3.15 | 11.0 | 0.00 | 0 | 0/20 |
| short-collisions-exact | lend-one | 2.59 | 15.6 | 0.00 | 0 | 0/20 |
| short-collisions-exact | lend-pages | 2.57 | 15.6 | 0.00 | 0 | 0/20 |
| short-collisions-exact | lend-soon | 2.52 | 15.4 | 0.00 | 0 | 0/20 |
| short-collisions-exact | v47 | 2.55 | 15.5 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | DuckDB | 4.42 | 20.0 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | lend-one | 3.74 | 20.5 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | lend-pages | 3.74 | 21.5 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | lend-soon | 3.88 | 22.6 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | v47 | 3.82 | 20.6 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | DuckDB | 5.81 | 27.4 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | lend-one | 4.51 | 27.2 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | lend-pages | 4.68 | 27.5 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | lend-soon | 4.94 | 27.7 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | v47 | 4.61 | 27.5 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | DuckDB | 10.02 | 55.9 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | lend-one | 7.46 | 42.4 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | lend-pages | 7.25 | 42.4 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | lend-soon | 7.31 | 41.5 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | v47 | 7.26 | 42.2 | 0.00 | 0 | 0/20 |
| large-4-exact | DuckDB | 40.82 | 277.4 | 0.00 | 0 | 0/20 |
| large-4-exact | lend-one | 50.37 | 337.5 | 0.00 | 0 | 0/20 |
| large-4-exact | lend-pages | 51.25 | 341.0 | 0.00 | 0 | 0/20 |
| large-4-exact | lend-soon | 53.27 | 343.4 | 0.00 | 0 | 0/20 |
| large-4-exact | v47 | 51.25 | 343.0 | 0.00 | 0 | 0/20 |
| report-Q14-8 | DuckDB | 74.74 | 507.1 | 0.00 | 0 | 0/20 |
| report-Q14-8 | lend-one | 46.24 | 239.0 | 0.00 | 0 | 0/20 |
| report-Q14-8 | lend-pages | 45.77 | 235.3 | 0.00 | 0 | 0/20 |
| report-Q14-8 | lend-soon | 47.10 | 236.0 | 0.00 | 0 | 0/20 |
| report-Q14-8 | v47 | 45.99 | 233.7 | 0.00 | 0 | 0/20 |
| report-Q15-8 | DuckDB | 61.55 | 403.4 | 0.00 | 0 | 0/20 |
| report-Q15-8 | lend-one | 50.27 | 257.5 | 0.00 | 0 | 0/20 |
| report-Q15-8 | lend-pages | 49.58 | 254.0 | 0.00 | 0 | 0/20 |
| report-Q15-8 | lend-soon | 49.65 | 258.5 | 0.00 | 0 | 0/20 |
| report-Q15-8 | v47 | 49.68 | 255.5 | 0.00 | 0 | 0/20 |

[lend48-a](lend48-a-stats.csv)
