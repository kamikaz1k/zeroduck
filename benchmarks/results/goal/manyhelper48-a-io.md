### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q5 distinct users | DuckDB | 362.33 | 2763.6 | 0.00 | 0 | 0/20 |
| Q5 distinct users | direct-index-next | 117.17 | 807.3 | 0.00 | 0 | 0/20 |
| Q5 distinct users | direct-lend | 115.96 | 786.2 | 0.00 | 0 | 0/20 |
| Q5 distinct users | direct-pages | 115.96 | 780.6 | 0.00 | 0 | 0/20 |
| Q5 distinct users | v47 | 109.38 | 738.7 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 472.61 | 3627.4 | 0.00 | 0 | 1/20 |
| Q6 distinct phrases | direct-index-next | 296.13 | 2139.2 | 0.00 | 0 | 2/20 |
| Q6 distinct phrases | direct-lend | 294.90 | 2137.3 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | direct-pages | 293.69 | 2151.3 | 0.00 | 0 | 1/20 |
| Q6 distinct phrases | v47 | 302.27 | 2194.8 | 0.00 | 0 | 4/20 |
| report-Q15-100 | DuckDB | 663.80 | 5125.5 | 0.00 | 0 | 0/20 |
| report-Q15-100 | direct-index-next | 381.45 | 2796.5 | 0.00 | 0 | 0/20 |
| report-Q15-100 | direct-lend | 358.70 | 2553.9 | 0.00 | 0 | 1/20 |
| report-Q15-100 | direct-pages | 433.82 | 3144.0 | 0.00 | 0 | 0/20 |
| report-Q15-100 | v47 | 397.30 | 2921.4 | 0.00 | 0 | 1/20 |
| phrases8 | DuckDB | 39.71 | 255.3 | 0.00 | 0 | 0/20 |
| phrases8 | direct-index-next | 29.67 | 155.8 | 0.00 | 0 | 0/20 |
| phrases8 | direct-lend | 26.80 | 167.2 | 0.00 | 0 | 0/20 |
| phrases8 | direct-pages | 27.22 | 164.0 | 0.00 | 0 | 0/20 |
| phrases8 | v47 | 29.46 | 154.4 | 0.00 | 0 | 0/20 |
| exact-URL-8 | DuckDB | 158.52 | 1111.3 | 0.00 | 0 | 0/20 |
| exact-URL-8 | direct-index-next | 128.53 | 781.6 | 0.00 | 0 | 0/20 |
| exact-URL-8 | direct-lend | 109.61 | 746.5 | 0.00 | 0 | 0/20 |
| exact-URL-8 | direct-pages | 104.54 | 710.1 | 0.00 | 0 | 0/20 |
| exact-URL-8 | v47 | 127.93 | 729.7 | 0.00 | 0 | 0/20 |
| exact-Title-8 | DuckDB | 177.44 | 1199.1 | 0.00 | 0 | 0/20 |
| exact-Title-8 | direct-index-next | 126.36 | 768.6 | 0.00 | 0 | 0/20 |
| exact-Title-8 | direct-lend | 118.52 | 802.7 | 0.00 | 0 | 0/20 |
| exact-Title-8 | direct-pages | 121.41 | 864.9 | 0.00 | 0 | 0/20 |
| exact-Title-8 | v47 | 132.34 | 790.8 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | DuckDB | 171.71 | 1187.4 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | direct-index-next | 114.30 | 686.5 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | direct-lend | 128.76 | 898.3 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | direct-pages | 115.40 | 776.9 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | v47 | 125.31 | 704.2 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | DuckDB | 5.80 | 25.6 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | direct-index-next | 1.44 | 5.8 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | direct-lend | 1.49 | 5.8 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | direct-pages | 1.40 | 5.7 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | v47 | 1.42 | 5.7 | 0.00 | 0 | 0/20 |
| exact-SearchPhrase-8 | DuckDB | 36.64 | 224.8 | 0.00 | 0 | 0/20 |
| exact-SearchPhrase-8 | direct-index-next | 29.46 | 155.0 | 0.00 | 0 | 0/20 |
| exact-SearchPhrase-8 | direct-lend | 25.86 | 157.7 | 0.00 | 0 | 0/20 |
| exact-SearchPhrase-8 | direct-pages | 26.15 | 161.4 | 0.00 | 0 | 0/20 |
| exact-SearchPhrase-8 | v47 | 28.90 | 153.4 | 0.00 | 0 | 0/20 |
| self-many-exact | DuckDB | 40.84 | 277.9 | 0.00 | 0 | 0/20 |
| self-many-exact | direct-index-next | 33.85 | 234.7 | 0.00 | 0 | 0/20 |
| self-many-exact | direct-lend | 29.69 | 207.2 | 0.00 | 0 | 0/20 |
| self-many-exact | direct-pages | 30.16 | 207.8 | 0.00 | 0 | 0/20 |
| self-many-exact | v47 | 30.37 | 207.0 | 0.00 | 0 | 0/20 |
| self-hot-exact | DuckDB | 17.95 | 113.4 | 0.00 | 0 | 0/20 |
| self-hot-exact | direct-index-next | 9.60 | 61.5 | 0.00 | 0 | 0/20 |
| self-hot-exact | direct-lend | 9.37 | 59.8 | 0.00 | 0 | 0/20 |
| self-hot-exact | direct-pages | 9.44 | 60.2 | 0.00 | 0 | 0/20 |
| self-hot-exact | v47 | 8.74 | 54.6 | 0.00 | 0 | 0/20 |
| self-spread-exact | DuckDB | 18.51 | 120.5 | 0.00 | 0 | 0/20 |
| self-spread-exact | direct-index-next | 10.09 | 63.9 | 0.00 | 0 | 0/20 |
| self-spread-exact | direct-lend | 10.06 | 64.5 | 0.00 | 0 | 0/20 |
| self-spread-exact | direct-pages | 10.07 | 64.3 | 0.00 | 0 | 0/20 |
| self-spread-exact | v47 | 8.90 | 55.4 | 0.00 | 0 | 0/20 |
| short-variable-exact | DuckDB | 4.53 | 18.5 | 0.00 | 0 | 0/20 |
| short-variable-exact | direct-index-next | 3.87 | 22.3 | 0.00 | 0 | 0/20 |
| short-variable-exact | direct-lend | 3.87 | 22.0 | 0.00 | 0 | 0/20 |
| short-variable-exact | direct-pages | 3.81 | 22.9 | 0.00 | 0 | 0/20 |
| short-variable-exact | v47 | 3.75 | 22.3 | 0.00 | 0 | 0/20 |
| short-collisions-exact | DuckDB | 3.10 | 10.9 | 0.00 | 0 | 0/20 |
| short-collisions-exact | direct-index-next | 2.72 | 15.8 | 0.00 | 0 | 0/20 |
| short-collisions-exact | direct-lend | 2.59 | 15.6 | 0.00 | 0 | 0/20 |
| short-collisions-exact | direct-pages | 2.68 | 15.7 | 0.00 | 0 | 0/20 |
| short-collisions-exact | v47 | 2.71 | 15.7 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | DuckDB | 4.36 | 20.4 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | direct-index-next | 3.86 | 22.7 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | direct-lend | 3.86 | 21.9 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | direct-pages | 3.81 | 21.2 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | v47 | 3.71 | 21.3 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | DuckDB | 10.44 | 58.7 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | direct-index-next | 7.25 | 42.5 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | direct-lend | 7.34 | 42.9 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | direct-pages | 7.36 | 43.0 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | v47 | 7.45 | 43.0 | 0.00 | 0 | 0/20 |
| large-4-exact | DuckDB | 48.07 | 318.5 | 0.00 | 0 | 0/20 |
| large-4-exact | direct-index-next | 58.32 | 385.2 | 0.00 | 0 | 0/20 |
| large-4-exact | direct-lend | 57.24 | 373.9 | 0.00 | 0 | 0/20 |
| large-4-exact | direct-pages | 59.62 | 382.2 | 0.00 | 0 | 0/20 |
| large-4-exact | v47 | 57.86 | 374.5 | 0.00 | 0 | 0/20 |
| large-17-exact | DuckDB | 201.19 | 1554.3 | 0.00 | 0 | 0/20 |
| large-17-exact | direct-index-next | 351.09 | 2472.0 | 0.00 | 0 | 0/20 |
| large-17-exact | direct-lend | 324.31 | 2317.4 | 0.00 | 0 | 0/20 |
| large-17-exact | direct-pages | 329.07 | 2386.1 | 0.00 | 0 | 0/20 |
| large-17-exact | v47 | 380.29 | 2823.9 | 0.00 | 0 | 0/20 |

[manyhelper48-a](manyhelper48-a-stats.csv)
