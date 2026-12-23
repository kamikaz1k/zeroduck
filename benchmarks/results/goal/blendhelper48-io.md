### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 61.34 | 243.4 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | direct-index-next | 29.02 | 141.7 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | lend-fixed | 29.59 | 138.7 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | direct-lend | 28.37 | 131.9 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | v47 | 29.28 | 140.9 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | DuckDB | 36.73 | 148.7 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | direct-index-next | 13.84 | 62.2 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | lend-fixed | 13.66 | 61.6 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | direct-lend | 13.82 | 60.6 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | v47 | 13.79 | 61.8 | 0.00 | 0 | 0/40 |
| Q5 distinct users | DuckDB | 330.26 | 2536.1 | 0.00 | 0 | 0/40 |
| Q5 distinct users | direct-index-next | 120.43 | 821.9 | 0.00 | 0 | 0/40 |
| Q5 distinct users | lend-fixed | 118.33 | 807.2 | 0.00 | 0 | 0/40 |
| Q5 distinct users | direct-lend | 113.91 | 777.4 | 0.00 | 0 | 0/40 |
| Q5 distinct users | v47 | 111.39 | 764.5 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | DuckDB | 425.28 | 3249.7 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | direct-index-next | 254.17 | 1876.0 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | lend-fixed | 255.69 | 1837.6 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | direct-lend | 253.90 | 1845.0 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | v47 | 266.13 | 1938.8 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | DuckDB | 476.17 | 3648.5 | 0.00 | 0 | 1/40 |
| Q13 phrase ranking | direct-index-next | 270.85 | 1969.6 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | lend-fixed | 319.44 | 2314.2 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | direct-lend | 279.17 | 2045.1 | 0.00 | 0 | 1/40 |
| Q13 phrase ranking | v47 | 285.46 | 2074.1 | 0.00 | 0 | 1/40 |
| report-Q9-100 | DuckDB | 450.80 | 3467.9 | 0.00 | 0 | 0/40 |
| report-Q9-100 | direct-index-next | 218.14 | 1457.6 | 0.00 | 0 | 0/40 |
| report-Q9-100 | lend-fixed | 222.76 | 1501.3 | 0.00 | 0 | 0/40 |
| report-Q9-100 | direct-lend | 203.49 | 1375.0 | 0.00 | 0 | 0/40 |
| report-Q9-100 | v47 | 234.45 | 1539.2 | 0.00 | 0 | 0/40 |
| report-Q11-100 | DuckDB | 131.70 | 995.5 | 0.00 | 0 | 1/40 |
| report-Q11-100 | direct-index-next | 54.61 | 385.8 | 0.00 | 0 | 0/40 |
| report-Q11-100 | lend-fixed | 54.47 | 386.0 | 0.00 | 0 | 0/40 |
| report-Q11-100 | direct-lend | 52.99 | 376.5 | 0.00 | 0 | 0/40 |
| report-Q11-100 | v47 | 53.25 | 384.2 | 0.00 | 0 | 0/40 |
| report-Q14-100 | DuckDB | 958.65 | 7436.6 | 4.84 | 0 | 33/40 |
| report-Q14-100 | direct-index-next | 399.36 | 2883.6 | 0.00 | 0 | 5/40 |
| report-Q14-100 | lend-fixed | 438.49 | 3131.0 | 0.00 | 0 | 7/40 |
| report-Q14-100 | direct-lend | 384.89 | 2761.5 | 0.00 | 0 | 3/40 |
| report-Q14-100 | v47 | 456.82 | 3355.5 | 0.00 | 0 | 3/40 |
| report-Q15-100 | DuckDB | 622.53 | 4820.8 | 0.00 | 0 | 1/40 |
| report-Q15-100 | direct-index-next | 368.85 | 2681.5 | 0.00 | 0 | 3/40 |
| report-Q15-100 | lend-fixed | 385.77 | 2784.3 | 0.00 | 0 | 1/40 |
| report-Q15-100 | direct-lend | 348.38 | 2535.3 | 0.00 | 0 | 1/40 |
| report-Q15-100 | v47 | 378.83 | 2781.9 | 0.00 | 0 | 1/40 |
| phrases8 | DuckDB | 38.62 | 243.6 | 0.00 | 0 | 0/40 |
| phrases8 | direct-index-next | 29.98 | 156.3 | 0.00 | 0 | 0/40 |
| phrases8 | lend-fixed | 26.02 | 156.6 | 0.00 | 0 | 0/40 |
| phrases8 | direct-lend | 25.90 | 156.0 | 0.00 | 0 | 0/40 |
| phrases8 | v47 | 29.29 | 153.3 | 0.00 | 0 | 0/40 |
| exact-URL-8 | DuckDB | 167.58 | 1129.0 | 0.00 | 0 | 0/40 |
| exact-URL-8 | direct-index-next | 117.60 | 721.9 | 0.00 | 0 | 0/40 |
| exact-URL-8 | lend-fixed | 110.11 | 733.8 | 0.00 | 0 | 0/40 |
| exact-URL-8 | direct-lend | 108.52 | 749.4 | 0.00 | 0 | 0/40 |
| exact-URL-8 | v47 | 116.63 | 685.1 | 0.00 | 0 | 0/40 |
| exact-Title-8 | DuckDB | 178.38 | 1189.4 | 0.00 | 0 | 0/40 |
| exact-Title-8 | direct-index-next | 130.30 | 796.5 | 0.00 | 0 | 0/40 |
| exact-Title-8 | lend-fixed | 111.45 | 753.6 | 0.00 | 0 | 0/40 |
| exact-Title-8 | direct-lend | 112.03 | 758.1 | 0.00 | 0 | 0/40 |
| exact-Title-8 | v47 | 124.39 | 753.7 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | DuckDB | 162.68 | 1141.0 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | direct-index-next | 121.36 | 724.3 | 0.00 | 0 | 1/40 |
| exact-Referer-8 | lend-fixed | 106.65 | 704.5 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | direct-lend | 111.55 | 760.7 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | v47 | 113.05 | 664.0 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | DuckDB | 5.41 | 24.1 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | direct-index-next | 1.31 | 5.4 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | lend-fixed | 1.30 | 5.4 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | direct-lend | 1.32 | 5.4 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | v47 | 1.31 | 5.4 | 0.00 | 0 | 0/40 |
| exact-SearchPhrase-8 | DuckDB | 37.95 | 241.0 | 0.00 | 0 | 0/40 |
| exact-SearchPhrase-8 | direct-index-next | 29.35 | 157.8 | 0.00 | 0 | 0/40 |
| exact-SearchPhrase-8 | lend-fixed | 25.42 | 154.6 | 0.00 | 0 | 0/40 |
| exact-SearchPhrase-8 | direct-lend | 26.21 | 156.4 | 0.00 | 0 | 0/40 |
| exact-SearchPhrase-8 | v47 | 29.00 | 154.8 | 0.00 | 0 | 0/40 |
| self-many-exact | DuckDB | 40.85 | 270.8 | 0.00 | 0 | 0/40 |
| self-many-exact | direct-index-next | 34.46 | 237.3 | 0.00 | 0 | 0/40 |
| self-many-exact | lend-fixed | 31.11 | 212.4 | 0.00 | 0 | 0/40 |
| self-many-exact | direct-lend | 32.96 | 221.4 | 0.00 | 0 | 0/40 |
| self-many-exact | v47 | 31.28 | 214.4 | 0.00 | 0 | 0/40 |
| self-hot-exact | DuckDB | 18.51 | 113.8 | 0.00 | 0 | 0/40 |
| self-hot-exact | direct-index-next | 9.51 | 61.9 | 0.00 | 0 | 0/40 |
| self-hot-exact | lend-fixed | 8.78 | 55.8 | 0.00 | 0 | 0/40 |
| self-hot-exact | direct-lend | 9.58 | 61.6 | 0.00 | 0 | 0/40 |
| self-hot-exact | v47 | 8.79 | 55.8 | 0.00 | 0 | 0/40 |
| self-spread-exact | DuckDB | 20.34 | 125.2 | 0.00 | 0 | 0/40 |
| self-spread-exact | direct-index-next | 10.56 | 65.0 | 0.00 | 0 | 0/40 |
| self-spread-exact | lend-fixed | 9.32 | 58.6 | 0.00 | 0 | 0/40 |
| self-spread-exact | direct-lend | 10.36 | 65.0 | 0.00 | 0 | 0/40 |
| self-spread-exact | v47 | 9.70 | 61.4 | 0.00 | 0 | 0/40 |
| self-dict-exact | DuckDB | 5.15 | 25.6 | 0.00 | 0 | 0/40 |
| self-dict-exact | direct-index-next | 2.24 | 12.4 | 0.00 | 0 | 0/40 |
| self-dict-exact | lend-fixed | 2.21 | 12.5 | 0.00 | 0 | 0/40 |
| self-dict-exact | direct-lend | 2.47 | 12.6 | 0.00 | 0 | 0/40 |
| self-dict-exact | v47 | 2.24 | 12.5 | 0.00 | 0 | 0/40 |
| short-variable-exact | DuckDB | 4.70 | 19.4 | 0.00 | 0 | 0/40 |
| short-variable-exact | direct-index-next | 4.03 | 23.5 | 0.00 | 0 | 0/40 |
| short-variable-exact | lend-fixed | 4.19 | 23.9 | 0.00 | 0 | 0/40 |
| short-variable-exact | direct-lend | 4.11 | 23.4 | 0.00 | 0 | 0/40 |
| short-variable-exact | v47 | 4.13 | 23.6 | 0.00 | 0 | 0/40 |
| short-collisions-exact | DuckDB | 3.26 | 11.2 | 0.00 | 0 | 0/40 |
| short-collisions-exact | direct-index-next | 2.67 | 15.8 | 0.00 | 0 | 0/40 |
| short-collisions-exact | lend-fixed | 2.59 | 15.5 | 0.00 | 0 | 0/40 |
| short-collisions-exact | direct-lend | 2.62 | 15.7 | 0.00 | 0 | 0/40 |
| short-collisions-exact | v47 | 2.65 | 15.7 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | DuckDB | 5.04 | 22.9 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | direct-index-next | 4.66 | 24.7 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | lend-fixed | 4.17 | 22.7 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | direct-lend | 4.26 | 22.6 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | v47 | 4.05 | 22.2 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | DuckDB | 11.39 | 62.8 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | direct-index-next | 8.31 | 48.3 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | lend-fixed | 7.82 | 44.6 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | direct-lend | 8.31 | 46.5 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | v47 | 7.87 | 45.1 | 0.00 | 0 | 0/40 |
| large-4-exact | DuckDB | 40.91 | 289.1 | 0.00 | 0 | 0/40 |
| large-4-exact | direct-index-next | 54.69 | 357.2 | 0.00 | 0 | 0/40 |
| large-4-exact | lend-fixed | 54.12 | 350.1 | 0.00 | 0 | 0/40 |
| large-4-exact | direct-lend | 52.81 | 348.4 | 0.00 | 0 | 0/40 |
| large-4-exact | v47 | 55.91 | 363.8 | 0.00 | 0 | 0/40 |
| large-17-exact | DuckDB | 202.94 | 1551.3 | 0.00 | 0 | 0/40 |
| large-17-exact | direct-index-next | 321.88 | 2330.0 | 0.00 | 0 | 0/40 |
| large-17-exact | lend-fixed | 368.45 | 2676.9 | 0.00 | 0 | 0/40 |
| large-17-exact | direct-lend | 329.37 | 2398.8 | 0.00 | 0 | 0/40 |
| large-17-exact | v47 | 372.37 | 2681.8 | 0.00 | 0 | 0/40 |
| pairs-shuffled | DuckDB | 31.34 | 215.5 | 0.00 | 0 | 0/40 |
| pairs-shuffled | direct-index-next | 21.59 | 130.2 | 0.00 | 0 | 0/40 |
| pairs-shuffled | lend-fixed | 23.12 | 137.8 | 0.00 | 0 | 0/40 |
| pairs-shuffled | direct-lend | 20.93 | 128.1 | 0.00 | 0 | 0/40 |
| pairs-shuffled | v47 | 23.24 | 137.4 | 0.00 | 0 | 0/40 |
| pairs-taxi | DuckDB | 97.09 | 744.3 | 0.00 | 0 | 0/40 |
| pairs-taxi | direct-index-next | 169.00 | 1072.0 | 0.00 | 0 | 0/40 |
| pairs-taxi | lend-fixed | 176.65 | 1118.7 | 0.00 | 0 | 0/40 |
| pairs-taxi | direct-lend | 163.92 | 1045.8 | 0.00 | 0 | 0/40 |
| pairs-taxi | v47 | 171.83 | 1080.1 | 0.00 | 0 | 0/40 |

[blendhelper48-a](blendhelper48-a-stats.csv) · [blendhelper48-b](blendhelper48-b-stats.csv)
