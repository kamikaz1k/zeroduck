### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 61.39 | 244.2 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | lend-one | 28.49 | 132.4 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | lend-pages | 27.99 | 129.9 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | lend-soon | 29.40 | 131.4 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | v47 | 28.12 | 125.3 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | DuckDB | 40.58 | 182.1 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | lend-one | 15.54 | 69.4 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | lend-pages | 15.54 | 70.4 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | lend-soon | 15.73 | 68.3 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | v47 | 15.56 | 68.7 | 0.00 | 0 | 0/40 |
| Q5 distinct users | DuckDB | 340.91 | 2620.0 | 0.00 | 0 | 0/40 |
| Q5 distinct users | lend-one | 108.67 | 743.0 | 0.00 | 0 | 0/40 |
| Q5 distinct users | lend-pages | 113.29 | 781.7 | 0.00 | 0 | 0/40 |
| Q5 distinct users | lend-soon | 112.83 | 773.0 | 0.00 | 0 | 0/40 |
| Q5 distinct users | v47 | 107.76 | 748.9 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | DuckDB | 448.43 | 3421.9 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | lend-one | 272.75 | 1972.7 | 0.00 | 0 | 3/40 |
| Q6 distinct phrases | lend-pages | 270.83 | 1964.9 | 0.00 | 0 | 4/40 |
| Q6 distinct phrases | lend-soon | 285.48 | 2099.1 | 0.00 | 0 | 2/40 |
| Q6 distinct phrases | v47 | 299.31 | 2168.9 | 0.00 | 0 | 1/40 |
| Q13 phrase ranking | DuckDB | 510.75 | 3897.1 | 0.00 | 0 | 1/40 |
| Q13 phrase ranking | lend-one | 294.87 | 2165.4 | 0.00 | 0 | 1/40 |
| Q13 phrase ranking | lend-pages | 282.84 | 2045.1 | 0.00 | 0 | 1/40 |
| Q13 phrase ranking | lend-soon | 289.35 | 2107.0 | 0.00 | 0 | 1/40 |
| Q13 phrase ranking | v47 | 299.76 | 2176.1 | 0.00 | 0 | 0/40 |
| phrases8 | DuckDB | 38.00 | 235.4 | 0.00 | 0 | 0/40 |
| phrases8 | lend-one | 25.38 | 156.1 | 0.00 | 0 | 0/40 |
| phrases8 | lend-pages | 25.89 | 157.4 | 0.00 | 0 | 0/40 |
| phrases8 | lend-soon | 25.74 | 154.2 | 0.00 | 0 | 0/40 |
| phrases8 | v47 | 28.87 | 153.6 | 0.00 | 0 | 0/40 |
| exact-SearchPhrase-8 | DuckDB | 38.48 | 233.1 | 0.00 | 0 | 0/40 |
| exact-SearchPhrase-8 | lend-one | 25.36 | 155.4 | 0.00 | 0 | 1/40 |
| exact-SearchPhrase-8 | lend-pages | 25.46 | 155.2 | 0.00 | 0 | 0/40 |
| exact-SearchPhrase-8 | lend-soon | 25.17 | 154.1 | 0.00 | 0 | 0/40 |
| exact-SearchPhrase-8 | v47 | 29.03 | 153.0 | 0.00 | 0 | 0/40 |
| exact-URL-8 | DuckDB | 155.54 | 1065.5 | 0.00 | 0 | 0/40 |
| exact-URL-8 | lend-one | 106.05 | 697.8 | 0.00 | 0 | 0/40 |
| exact-URL-8 | lend-pages | 99.99 | 695.8 | 0.00 | 0 | 0/40 |
| exact-URL-8 | lend-soon | 98.67 | 676.9 | 0.00 | 0 | 0/40 |
| exact-URL-8 | v47 | 112.23 | 676.6 | 0.00 | 0 | 0/40 |
| exact-Title-8 | DuckDB | 182.21 | 1228.2 | 0.00 | 0 | 0/40 |
| exact-Title-8 | lend-one | 115.99 | 790.2 | 0.00 | 0 | 0/40 |
| exact-Title-8 | lend-pages | 116.22 | 797.7 | 0.00 | 0 | 0/40 |
| exact-Title-8 | lend-soon | 112.80 | 799.3 | 0.00 | 0 | 0/40 |
| exact-Title-8 | v47 | 127.08 | 776.3 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | DuckDB | 157.99 | 1089.4 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | lend-one | 108.36 | 706.7 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | lend-pages | 106.64 | 703.7 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | lend-soon | 110.37 | 750.7 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | v47 | 115.32 | 678.7 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | DuckDB | 6.18 | 26.7 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | lend-one | 1.56 | 6.0 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | lend-pages | 1.62 | 6.0 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | lend-soon | 1.49 | 5.9 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | v47 | 1.54 | 6.0 | 0.00 | 0 | 0/40 |
| self-many-exact | DuckDB | 41.90 | 278.6 | 0.00 | 0 | 0/40 |
| self-many-exact | lend-one | 31.65 | 217.0 | 0.00 | 0 | 0/40 |
| self-many-exact | lend-pages | 31.54 | 213.8 | 0.00 | 0 | 0/40 |
| self-many-exact | lend-soon | 31.62 | 217.7 | 0.00 | 0 | 0/40 |
| self-many-exact | v47 | 32.90 | 225.7 | 0.00 | 0 | 0/40 |
| self-hot-exact | DuckDB | 18.75 | 116.8 | 0.00 | 0 | 0/40 |
| self-hot-exact | lend-one | 8.83 | 55.5 | 0.00 | 0 | 0/40 |
| self-hot-exact | lend-pages | 8.81 | 56.0 | 0.00 | 0 | 0/40 |
| self-hot-exact | lend-soon | 8.95 | 56.1 | 0.00 | 0 | 0/40 |
| self-hot-exact | v47 | 9.03 | 56.1 | 0.00 | 0 | 0/40 |
| short-variable-exact | DuckDB | 4.65 | 18.9 | 0.00 | 0 | 0/40 |
| short-variable-exact | lend-one | 3.95 | 22.6 | 0.00 | 0 | 0/40 |
| short-variable-exact | lend-pages | 3.91 | 22.8 | 0.00 | 0 | 0/40 |
| short-variable-exact | lend-soon | 3.89 | 22.7 | 0.00 | 0 | 0/40 |
| short-variable-exact | v47 | 3.85 | 22.4 | 0.00 | 0 | 0/40 |
| short-collisions-exact | DuckDB | 3.85 | 13.5 | 0.00 | 0 | 0/40 |
| short-collisions-exact | lend-one | 3.74 | 17.3 | 0.00 | 0 | 0/40 |
| short-collisions-exact | lend-pages | 3.99 | 17.7 | 0.00 | 0 | 0/40 |
| short-collisions-exact | lend-soon | 4.01 | 17.5 | 0.00 | 0 | 0/40 |
| short-collisions-exact | v47 | 4.11 | 17.8 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | DuckDB | 4.43 | 20.1 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | lend-one | 3.78 | 20.6 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | lend-pages | 3.73 | 21.4 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | lend-soon | 3.94 | 22.5 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | v47 | 3.87 | 21.5 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-exact | DuckDB | 5.88 | 28.3 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-exact | lend-one | 4.77 | 27.3 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-exact | lend-pages | 4.79 | 27.6 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-exact | lend-soon | 5.05 | 28.0 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-exact | v47 | 4.89 | 27.9 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | DuckDB | 10.25 | 56.3 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | lend-one | 7.30 | 42.2 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | lend-pages | 7.31 | 42.4 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | lend-soon | 7.35 | 42.5 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | v47 | 7.24 | 42.0 | 0.00 | 0 | 0/40 |
| large-4-exact | DuckDB | 41.11 | 285.0 | 0.00 | 0 | 0/40 |
| large-4-exact | lend-one | 53.53 | 347.0 | 0.00 | 0 | 0/40 |
| large-4-exact | lend-pages | 54.86 | 349.9 | 0.00 | 0 | 0/40 |
| large-4-exact | lend-soon | 55.13 | 351.8 | 0.00 | 0 | 0/40 |
| large-4-exact | v47 | 54.25 | 349.5 | 0.00 | 0 | 0/40 |
| report-Q14-8 | DuckDB | 79.93 | 540.2 | 0.00 | 0 | 1/40 |
| report-Q14-8 | lend-one | 49.02 | 257.1 | 0.00 | 0 | 0/40 |
| report-Q14-8 | lend-pages | 48.39 | 260.3 | 0.00 | 0 | 0/40 |
| report-Q14-8 | lend-soon | 47.84 | 248.4 | 0.00 | 0 | 0/40 |
| report-Q14-8 | v47 | 48.73 | 257.8 | 0.00 | 0 | 0/40 |
| report-Q15-8 | DuckDB | 60.62 | 395.4 | 0.00 | 0 | 0/40 |
| report-Q15-8 | lend-one | 50.56 | 265.0 | 0.00 | 0 | 0/40 |
| report-Q15-8 | lend-pages | 50.61 | 265.2 | 0.00 | 0 | 0/40 |
| report-Q15-8 | lend-soon | 50.85 | 275.4 | 0.00 | 0 | 0/40 |
| report-Q15-8 | v47 | 49.68 | 255.5 | 0.00 | 0 | 0/40 |

[lend48-a](lend48-a-stats.csv) · [lend48-b](lend48-b-stats.csv)
