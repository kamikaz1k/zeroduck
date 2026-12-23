### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 61.39 | 248.0 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | lend-soon | 29.84 | 132.6 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | lend-pages | 28.61 | 132.9 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | lend-one | 28.89 | 134.3 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v47 | 29.43 | 133.8 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | DuckDB | 50.58 | 235.0 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | lend-soon | 17.40 | 80.6 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | lend-pages | 19.17 | 83.5 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | lend-one | 18.01 | 80.4 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | v47 | 16.84 | 76.2 | 0.00 | 0 | 0/20 |
| Q5 distinct users | DuckDB | 345.54 | 2667.8 | 0.00 | 0 | 0/20 |
| Q5 distinct users | lend-soon | 112.83 | 773.0 | 0.00 | 0 | 0/20 |
| Q5 distinct users | lend-pages | 118.29 | 814.7 | 0.00 | 0 | 0/20 |
| Q5 distinct users | lend-one | 110.75 | 763.9 | 0.00 | 0 | 0/20 |
| Q5 distinct users | v47 | 107.18 | 730.7 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 483.97 | 3714.0 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | lend-soon | 285.48 | 2099.1 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | lend-pages | 258.12 | 1878.6 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | lend-one | 284.38 | 2069.0 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v47 | 295.01 | 2132.1 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | DuckDB | 557.32 | 4269.4 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | lend-soon | 285.33 | 2095.9 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | lend-pages | 284.27 | 2075.5 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | lend-one | 291.21 | 2114.0 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | v47 | 275.11 | 1955.3 | 0.00 | 0 | 0/20 |
| report-Q15-8 | DuckDB | 60.22 | 394.6 | 0.00 | 0 | 0/20 |
| report-Q15-8 | lend-soon | 52.78 | 289.3 | 0.00 | 0 | 0/20 |
| report-Q15-8 | lend-pages | 52.49 | 291.7 | 0.00 | 0 | 0/20 |
| report-Q15-8 | lend-one | 51.27 | 270.0 | 0.00 | 0 | 0/20 |
| report-Q15-8 | v47 | 49.77 | 265.5 | 0.00 | 0 | 0/20 |
| report-Q14-8 | DuckDB | 108.24 | 702.9 | 0.00 | 0 | 1/20 |
| report-Q14-8 | lend-soon | 50.66 | 278.7 | 0.00 | 0 | 0/20 |
| report-Q14-8 | lend-pages | 56.46 | 295.5 | 0.00 | 0 | 0/20 |
| report-Q14-8 | lend-one | 55.44 | 312.9 | 0.00 | 0 | 0/20 |
| report-Q14-8 | v47 | 54.95 | 287.4 | 0.00 | 0 | 0/20 |
| large-4-exact | DuckDB | 42.73 | 295.0 | 0.00 | 0 | 0/20 |
| large-4-exact | lend-soon | 55.98 | 353.8 | 0.00 | 0 | 0/20 |
| large-4-exact | lend-pages | 55.80 | 359.5 | 0.00 | 0 | 0/20 |
| large-4-exact | lend-one | 55.50 | 357.1 | 0.00 | 0 | 0/20 |
| large-4-exact | v47 | 59.25 | 379.1 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | DuckDB | 10.68 | 58.3 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | lend-soon | 7.44 | 42.7 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | lend-pages | 7.33 | 42.4 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | lend-one | 7.24 | 42.2 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | v47 | 7.21 | 41.9 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | DuckDB | 6.20 | 29.8 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | lend-soon | 5.07 | 28.3 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | lend-pages | 5.51 | 29.5 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | lend-one | 5.12 | 28.1 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | v47 | 5.05 | 28.1 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | DuckDB | 4.44 | 20.1 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | lend-soon | 3.97 | 22.4 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | lend-pages | 3.71 | 21.3 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | lend-one | 3.80 | 21.3 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | v47 | 4.01 | 21.8 | 0.00 | 0 | 0/20 |
| short-collisions-exact | DuckDB | 4.71 | 16.8 | 0.00 | 0 | 0/20 |
| short-collisions-exact | lend-soon | 4.44 | 19.4 | 0.00 | 0 | 0/20 |
| short-collisions-exact | lend-pages | 4.32 | 18.8 | 0.00 | 0 | 0/20 |
| short-collisions-exact | lend-one | 4.50 | 19.1 | 0.00 | 0 | 0/20 |
| short-collisions-exact | v47 | 4.48 | 19.7 | 0.00 | 0 | 0/20 |
| short-variable-exact | DuckDB | 5.09 | 20.4 | 0.00 | 0 | 0/20 |
| short-variable-exact | lend-soon | 4.14 | 23.3 | 0.00 | 0 | 0/20 |
| short-variable-exact | lend-pages | 4.09 | 23.6 | 0.00 | 0 | 0/20 |
| short-variable-exact | lend-one | 4.13 | 23.6 | 0.00 | 0 | 0/20 |
| short-variable-exact | v47 | 4.21 | 23.3 | 0.00 | 0 | 0/20 |
| self-hot-exact | DuckDB | 21.10 | 134.3 | 0.00 | 0 | 0/20 |
| self-hot-exact | lend-soon | 9.94 | 60.7 | 0.00 | 0 | 0/20 |
| self-hot-exact | lend-pages | 10.52 | 65.7 | 0.00 | 0 | 0/20 |
| self-hot-exact | lend-one | 10.56 | 69.7 | 0.00 | 0 | 0/20 |
| self-hot-exact | v47 | 9.72 | 64.5 | 0.00 | 0 | 0/20 |
| self-many-exact | DuckDB | 42.43 | 291.6 | 0.00 | 0 | 0/20 |
| self-many-exact | lend-soon | 35.32 | 241.5 | 0.00 | 0 | 0/20 |
| self-many-exact | lend-pages | 33.84 | 228.6 | 0.00 | 0 | 0/20 |
| self-many-exact | lend-one | 33.74 | 238.4 | 0.00 | 0 | 0/20 |
| self-many-exact | v47 | 33.62 | 228.9 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | DuckDB | 6.80 | 28.7 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | lend-soon | 1.56 | 6.0 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | lend-pages | 1.71 | 6.4 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | lend-one | 1.76 | 6.5 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | v47 | 1.61 | 6.2 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | DuckDB | 153.32 | 1066.7 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | lend-soon | 110.70 | 750.7 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | lend-pages | 103.56 | 695.5 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | lend-one | 108.60 | 717.9 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | v47 | 113.16 | 671.3 | 0.00 | 0 | 0/20 |
| exact-Title-8 | DuckDB | 177.04 | 1181.1 | 0.00 | 0 | 0/20 |
| exact-Title-8 | lend-soon | 113.73 | 808.5 | 0.00 | 0 | 0/20 |
| exact-Title-8 | lend-pages | 118.26 | 843.7 | 0.00 | 0 | 0/20 |
| exact-Title-8 | lend-one | 111.64 | 778.1 | 0.00 | 0 | 0/20 |
| exact-Title-8 | v47 | 127.08 | 789.7 | 0.00 | 0 | 0/20 |
| exact-URL-8 | DuckDB | 156.75 | 1076.1 | 0.00 | 0 | 0/20 |
| exact-URL-8 | lend-soon | 103.35 | 697.0 | 0.00 | 0 | 0/20 |
| exact-URL-8 | lend-pages | 99.17 | 685.3 | 0.00 | 0 | 0/20 |
| exact-URL-8 | lend-one | 103.13 | 682.8 | 0.00 | 0 | 0/20 |
| exact-URL-8 | v47 | 114.62 | 695.1 | 0.00 | 0 | 0/20 |
| exact-SearchPhrase-8 | DuckDB | 38.48 | 230.9 | 0.00 | 0 | 0/20 |
| exact-SearchPhrase-8 | lend-soon | 25.42 | 152.8 | 0.00 | 0 | 0/20 |
| exact-SearchPhrase-8 | lend-pages | 25.78 | 155.2 | 0.00 | 0 | 0/20 |
| exact-SearchPhrase-8 | lend-one | 25.07 | 153.7 | 0.00 | 0 | 0/20 |
| exact-SearchPhrase-8 | v47 | 29.00 | 152.0 | 0.00 | 0 | 0/20 |
| phrases8 | DuckDB | 38.25 | 234.8 | 0.00 | 0 | 0/20 |
| phrases8 | lend-soon | 25.46 | 153.6 | 0.00 | 0 | 0/20 |
| phrases8 | lend-pages | 25.89 | 157.4 | 0.00 | 0 | 0/20 |
| phrases8 | lend-one | 25.46 | 156.4 | 0.00 | 0 | 0/20 |
| phrases8 | v47 | 29.15 | 159.2 | 0.00 | 0 | 0/20 |

[lend48-b](lend48-b-stats.csv)
