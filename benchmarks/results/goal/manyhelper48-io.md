### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q5 distinct users | DuckDB | 355.11 | 2713.5 | 0.00 | 0 | 0/40 |
| Q5 distinct users | direct-index-next | 113.73 | 779.4 | 0.00 | 0 | 0/40 |
| Q5 distinct users | direct-lend | 110.00 | 749.1 | 0.00 | 0 | 0/40 |
| Q5 distinct users | direct-pages | 115.96 | 780.9 | 0.00 | 0 | 0/40 |
| Q5 distinct users | v47 | 109.92 | 741.5 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | DuckDB | 449.21 | 3463.2 | 0.00 | 0 | 1/40 |
| Q6 distinct phrases | direct-index-next | 259.08 | 1877.1 | 0.00 | 0 | 2/40 |
| Q6 distinct phrases | direct-lend | 255.46 | 1852.6 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | direct-pages | 262.10 | 1902.6 | 0.00 | 0 | 1/40 |
| Q6 distinct phrases | v47 | 293.18 | 2159.1 | 0.00 | 0 | 4/40 |
| report-Q15-100 | DuckDB | 633.04 | 4837.6 | 0.00 | 0 | 0/40 |
| report-Q15-100 | direct-index-next | 374.59 | 2707.9 | 0.00 | 0 | 2/40 |
| report-Q15-100 | direct-lend | 368.56 | 2644.6 | 0.00 | 0 | 5/40 |
| report-Q15-100 | direct-pages | 385.91 | 2840.7 | 0.00 | 0 | 2/40 |
| report-Q15-100 | v47 | 378.52 | 2764.9 | 0.00 | 0 | 6/40 |
| phrases8 | DuckDB | 40.79 | 258.4 | 0.00 | 0 | 0/40 |
| phrases8 | direct-index-next | 29.81 | 158.2 | 0.00 | 0 | 0/40 |
| phrases8 | direct-lend | 27.07 | 169.4 | 0.00 | 0 | 0/40 |
| phrases8 | direct-pages | 27.79 | 167.7 | 0.00 | 0 | 0/40 |
| phrases8 | v47 | 29.50 | 158.5 | 0.00 | 0 | 0/40 |
| exact-URL-8 | DuckDB | 169.01 | 1149.3 | 0.00 | 0 | 0/40 |
| exact-URL-8 | direct-index-next | 118.03 | 713.1 | 0.00 | 0 | 0/40 |
| exact-URL-8 | direct-lend | 112.07 | 754.6 | 0.00 | 0 | 0/40 |
| exact-URL-8 | direct-pages | 102.74 | 705.8 | 0.00 | 0 | 0/40 |
| exact-URL-8 | v47 | 120.76 | 720.6 | 0.00 | 0 | 0/40 |
| exact-Title-8 | DuckDB | 205.06 | 1401.0 | 0.00 | 0 | 0/40 |
| exact-Title-8 | direct-index-next | 133.18 | 821.8 | 0.00 | 0 | 0/40 |
| exact-Title-8 | direct-lend | 125.87 | 855.0 | 0.00 | 0 | 0/40 |
| exact-Title-8 | direct-pages | 124.58 | 884.2 | 0.00 | 0 | 0/40 |
| exact-Title-8 | v47 | 134.54 | 796.0 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | DuckDB | 181.18 | 1221.0 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | direct-index-next | 116.28 | 705.9 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | direct-lend | 116.14 | 772.8 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | direct-pages | 115.40 | 764.2 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | v47 | 125.17 | 704.4 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | DuckDB | 5.92 | 25.6 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | direct-index-next | 1.45 | 5.8 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | direct-lend | 1.48 | 5.9 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | direct-pages | 1.44 | 5.8 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | v47 | 1.45 | 5.8 | 0.00 | 0 | 0/40 |
| exact-SearchPhrase-8 | DuckDB | 39.42 | 240.1 | 0.00 | 0 | 0/40 |
| exact-SearchPhrase-8 | direct-index-next | 29.82 | 160.0 | 0.00 | 0 | 0/40 |
| exact-SearchPhrase-8 | direct-lend | 27.10 | 167.5 | 0.00 | 0 | 0/40 |
| exact-SearchPhrase-8 | direct-pages | 26.66 | 165.0 | 0.00 | 0 | 0/40 |
| exact-SearchPhrase-8 | v47 | 29.08 | 158.3 | 0.00 | 0 | 0/40 |
| self-many-exact | DuckDB | 40.84 | 278.8 | 0.00 | 0 | 0/40 |
| self-many-exact | direct-index-next | 31.89 | 219.9 | 0.00 | 0 | 0/40 |
| self-many-exact | direct-lend | 30.39 | 209.9 | 0.00 | 0 | 0/40 |
| self-many-exact | direct-pages | 30.73 | 209.0 | 0.00 | 0 | 0/40 |
| self-many-exact | v47 | 30.94 | 210.7 | 0.00 | 0 | 0/40 |
| self-hot-exact | DuckDB | 17.71 | 112.1 | 0.00 | 0 | 0/40 |
| self-hot-exact | direct-index-next | 9.41 | 60.7 | 0.00 | 0 | 0/40 |
| self-hot-exact | direct-lend | 9.36 | 59.9 | 0.00 | 0 | 0/40 |
| self-hot-exact | direct-pages | 9.41 | 60.3 | 0.00 | 0 | 0/40 |
| self-hot-exact | v47 | 8.74 | 54.9 | 0.00 | 0 | 0/40 |
| self-spread-exact | DuckDB | 18.75 | 121.2 | 0.00 | 0 | 0/40 |
| self-spread-exact | direct-index-next | 9.96 | 63.7 | 0.00 | 0 | 0/40 |
| self-spread-exact | direct-lend | 9.97 | 63.9 | 0.00 | 0 | 0/40 |
| self-spread-exact | direct-pages | 10.01 | 63.6 | 0.00 | 0 | 0/40 |
| self-spread-exact | v47 | 8.89 | 55.4 | 0.00 | 0 | 0/40 |
| short-variable-exact | DuckDB | 4.63 | 18.9 | 0.00 | 0 | 0/40 |
| short-variable-exact | direct-index-next | 3.98 | 23.1 | 0.00 | 0 | 0/40 |
| short-variable-exact | direct-lend | 3.91 | 22.0 | 0.00 | 0 | 0/40 |
| short-variable-exact | direct-pages | 3.90 | 23.0 | 0.00 | 0 | 0/40 |
| short-variable-exact | v47 | 3.85 | 22.5 | 0.00 | 0 | 0/40 |
| short-collisions-exact | DuckDB | 3.04 | 10.7 | 0.00 | 0 | 0/40 |
| short-collisions-exact | direct-index-next | 2.53 | 15.5 | 0.00 | 0 | 0/40 |
| short-collisions-exact | direct-lend | 2.53 | 15.5 | 0.00 | 0 | 0/40 |
| short-collisions-exact | direct-pages | 2.61 | 15.6 | 0.00 | 0 | 0/40 |
| short-collisions-exact | v47 | 2.57 | 15.5 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | DuckDB | 4.64 | 21.4 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | direct-index-next | 4.01 | 22.9 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | direct-lend | 3.94 | 22.6 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | direct-pages | 3.88 | 22.0 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | v47 | 3.82 | 22.1 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | DuckDB | 10.25 | 57.5 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | direct-index-next | 7.27 | 42.7 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | direct-lend | 7.45 | 42.9 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | direct-pages | 7.31 | 43.0 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | v47 | 7.38 | 42.4 | 0.00 | 0 | 0/40 |
| large-4-exact | DuckDB | 46.51 | 323.7 | 0.00 | 0 | 0/40 |
| large-4-exact | direct-index-next | 61.36 | 400.3 | 0.00 | 0 | 0/40 |
| large-4-exact | direct-lend | 58.57 | 382.5 | 0.00 | 0 | 0/40 |
| large-4-exact | direct-pages | 59.71 | 386.2 | 0.00 | 0 | 0/40 |
| large-4-exact | v47 | 61.46 | 392.4 | 0.00 | 0 | 0/40 |
| large-17-exact | DuckDB | 241.39 | 1859.5 | 0.00 | 0 | 0/40 |
| large-17-exact | direct-index-next | 367.62 | 2669.3 | 0.00 | 0 | 0/40 |
| large-17-exact | direct-lend | 337.04 | 2437.9 | 0.00 | 0 | 0/40 |
| large-17-exact | direct-pages | 331.96 | 2420.3 | 0.00 | 0 | 0/40 |
| large-17-exact | v47 | 409.25 | 3025.8 | 0.00 | 0 | 0/40 |

[manyhelper48-a](manyhelper48-a-stats.csv) · [manyhelper48-b](manyhelper48-b-stats.csv)
