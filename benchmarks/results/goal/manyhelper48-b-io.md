### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q5 distinct users | DuckDB | 336.56 | 2550.3 | 0.00 | 0 | 0/20 |
| Q5 distinct users | direct-pages | 114.30 | 798.1 | 0.00 | 0 | 0/20 |
| Q5 distinct users | direct-lend | 107.63 | 730.4 | 0.00 | 0 | 0/20 |
| Q5 distinct users | direct-index-next | 111.42 | 752.9 | 0.00 | 0 | 0/20 |
| Q5 distinct users | v47 | 110.18 | 743.9 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 415.97 | 3208.0 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | direct-pages | 255.08 | 1878.5 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | direct-lend | 249.78 | 1771.1 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | direct-index-next | 251.57 | 1828.0 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v47 | 287.46 | 2134.5 | 0.00 | 0 | 0/20 |
| large-17-exact | DuckDB | 250.75 | 1903.9 | 0.00 | 0 | 0/20 |
| large-17-exact | direct-pages | 338.54 | 2473.0 | 0.00 | 0 | 0/20 |
| large-17-exact | direct-lend | 364.18 | 2599.4 | 0.00 | 0 | 0/20 |
| large-17-exact | direct-index-next | 453.65 | 3278.6 | 0.00 | 0 | 0/20 |
| large-17-exact | v47 | 422.56 | 3078.8 | 0.00 | 0 | 0/20 |
| large-4-exact | DuckDB | 45.87 | 323.7 | 0.00 | 0 | 0/20 |
| large-4-exact | direct-pages | 59.79 | 390.0 | 0.00 | 0 | 0/20 |
| large-4-exact | direct-lend | 61.35 | 401.5 | 0.00 | 0 | 0/20 |
| large-4-exact | direct-index-next | 62.19 | 409.0 | 0.00 | 0 | 0/20 |
| large-4-exact | v47 | 62.41 | 400.3 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | DuckDB | 9.90 | 56.8 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | direct-pages | 7.27 | 42.9 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | direct-lend | 7.47 | 42.8 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | direct-index-next | 7.31 | 42.8 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | v47 | 7.33 | 42.2 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | DuckDB | 4.96 | 22.8 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | direct-pages | 4.35 | 24.1 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | direct-lend | 4.27 | 23.8 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | direct-index-next | 4.18 | 23.4 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | v47 | 4.03 | 23.2 | 0.00 | 0 | 0/20 |
| short-collisions-exact | DuckDB | 2.88 | 10.4 | 0.00 | 0 | 0/20 |
| short-collisions-exact | direct-pages | 2.59 | 15.5 | 0.00 | 0 | 0/20 |
| short-collisions-exact | direct-lend | 2.50 | 15.4 | 0.00 | 0 | 0/20 |
| short-collisions-exact | direct-index-next | 2.50 | 15.4 | 0.00 | 0 | 0/20 |
| short-collisions-exact | v47 | 2.53 | 15.4 | 0.00 | 0 | 0/20 |
| short-variable-exact | DuckDB | 4.78 | 20.2 | 0.00 | 0 | 0/20 |
| short-variable-exact | direct-pages | 3.98 | 23.1 | 0.00 | 0 | 0/20 |
| short-variable-exact | direct-lend | 3.98 | 22.4 | 0.00 | 0 | 0/20 |
| short-variable-exact | direct-index-next | 4.11 | 23.4 | 0.00 | 0 | 0/20 |
| short-variable-exact | v47 | 3.98 | 22.9 | 0.00 | 0 | 0/20 |
| self-spread-exact | DuckDB | 19.09 | 128.3 | 0.00 | 0 | 0/20 |
| self-spread-exact | direct-pages | 9.67 | 61.9 | 0.00 | 0 | 0/20 |
| self-spread-exact | direct-lend | 9.76 | 62.9 | 0.00 | 0 | 0/20 |
| self-spread-exact | direct-index-next | 9.89 | 62.7 | 0.00 | 0 | 0/20 |
| self-spread-exact | v47 | 8.89 | 55.4 | 0.00 | 0 | 0/20 |
| self-hot-exact | DuckDB | 17.70 | 111.5 | 0.00 | 0 | 0/20 |
| self-hot-exact | direct-pages | 9.41 | 60.7 | 0.00 | 0 | 0/20 |
| self-hot-exact | direct-lend | 9.34 | 59.9 | 0.00 | 0 | 0/20 |
| self-hot-exact | direct-index-next | 9.34 | 60.4 | 0.00 | 0 | 0/20 |
| self-hot-exact | v47 | 8.75 | 54.9 | 0.00 | 0 | 0/20 |
| self-many-exact | DuckDB | 41.50 | 278.8 | 0.00 | 0 | 0/20 |
| self-many-exact | direct-pages | 32.12 | 219.4 | 0.00 | 0 | 0/20 |
| self-many-exact | direct-lend | 31.95 | 216.8 | 0.00 | 0 | 0/20 |
| self-many-exact | direct-index-next | 30.22 | 207.8 | 0.00 | 0 | 0/20 |
| self-many-exact | v47 | 31.13 | 213.2 | 0.00 | 0 | 0/20 |
| exact-SearchPhrase-8 | DuckDB | 44.93 | 276.9 | 0.00 | 0 | 0/20 |
| exact-SearchPhrase-8 | direct-pages | 27.68 | 172.5 | 0.00 | 0 | 0/20 |
| exact-SearchPhrase-8 | direct-lend | 30.19 | 179.9 | 0.00 | 0 | 0/20 |
| exact-SearchPhrase-8 | direct-index-next | 32.04 | 176.8 | 0.00 | 0 | 0/20 |
| exact-SearchPhrase-8 | v47 | 30.29 | 166.3 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | DuckDB | 6.15 | 25.8 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | direct-pages | 1.45 | 5.9 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | direct-lend | 1.48 | 6.0 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | direct-index-next | 1.45 | 6.0 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | v47 | 1.54 | 6.0 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | DuckDB | 183.30 | 1221.0 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | direct-pages | 113.96 | 757.8 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | direct-lend | 111.03 | 738.7 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | direct-index-next | 132.61 | 792.5 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | v47 | 121.85 | 714.6 | 0.00 | 0 | 0/20 |
| exact-Title-8 | DuckDB | 231.76 | 1535.4 | 0.00 | 0 | 0/20 |
| exact-Title-8 | direct-pages | 137.87 | 993.2 | 0.00 | 0 | 0/20 |
| exact-Title-8 | direct-lend | 137.79 | 962.4 | 0.00 | 0 | 0/20 |
| exact-Title-8 | direct-index-next | 154.63 | 917.2 | 0.00 | 0 | 0/20 |
| exact-Title-8 | v47 | 143.51 | 877.5 | 0.00 | 0 | 0/20 |
| exact-URL-8 | DuckDB | 172.25 | 1177.7 | 0.00 | 0 | 0/20 |
| exact-URL-8 | direct-pages | 101.25 | 702.5 | 0.00 | 0 | 0/20 |
| exact-URL-8 | direct-lend | 115.94 | 767.2 | 0.00 | 0 | 0/20 |
| exact-URL-8 | direct-index-next | 114.64 | 705.1 | 0.00 | 0 | 0/20 |
| exact-URL-8 | v47 | 119.65 | 718.9 | 0.00 | 0 | 0/20 |
| phrases8 | DuckDB | 41.30 | 258.4 | 0.00 | 0 | 0/20 |
| phrases8 | direct-pages | 28.03 | 169.1 | 0.00 | 0 | 0/20 |
| phrases8 | direct-lend | 27.40 | 169.6 | 0.00 | 0 | 0/20 |
| phrases8 | direct-index-next | 30.30 | 162.9 | 0.00 | 0 | 0/20 |
| phrases8 | v47 | 29.55 | 165.0 | 0.00 | 0 | 0/20 |
| report-Q15-100 | DuckDB | 615.76 | 4754.9 | 0.00 | 0 | 0/20 |
| report-Q15-100 | direct-pages | 358.33 | 2608.4 | 0.00 | 0 | 2/20 |
| report-Q15-100 | direct-lend | 377.50 | 2750.0 | 0.00 | 0 | 4/20 |
| report-Q15-100 | direct-index-next | 369.22 | 2667.8 | 0.00 | 0 | 2/20 |
| report-Q15-100 | v47 | 366.91 | 2662.6 | 0.00 | 0 | 5/20 |

[manyhelper48-b](manyhelper48-b-stats.csv)
