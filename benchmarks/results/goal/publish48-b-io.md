### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 55.59 | 226.4 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | publish-dense | 26.75 | 119.5 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | exact-dense | 27.95 | 127.1 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | publish-first | 26.49 | 118.5 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v47 | 26.42 | 120.8 | 0.00 | 0 | 0/20 |
| Q5 distinct users | DuckDB | 317.55 | 2417.5 | 0.00 | 0 | 0/20 |
| Q5 distinct users | publish-dense | 103.22 | 703.5 | 0.00 | 0 | 0/20 |
| Q5 distinct users | exact-dense | 106.65 | 726.5 | 0.00 | 0 | 0/20 |
| Q5 distinct users | publish-first | 103.81 | 707.5 | 0.00 | 0 | 0/20 |
| Q5 distinct users | v47 | 105.42 | 717.6 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 406.88 | 3131.7 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | publish-dense | 240.57 | 1742.5 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | exact-dense | 235.20 | 1700.4 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | publish-first | 250.86 | 1821.7 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v47 | 249.27 | 1801.3 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | DuckDB | 422.36 | 3235.7 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | publish-dense | 280.77 | 1977.2 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | exact-dense | 254.48 | 1838.7 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | publish-first | 261.89 | 1857.8 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | v47 | 271.04 | 1973.3 | 0.00 | 0 | 0/20 |
| self-dict-group | DuckDB | 5.99 | 30.2 | 0.00 | 0 | 0/20 |
| self-dict-group | publish-dense | 3.98 | 26.7 | 0.00 | 0 | 0/20 |
| self-dict-group | exact-dense | 3.90 | 25.6 | 0.00 | 0 | 0/20 |
| self-dict-group | publish-first | 3.82 | 25.3 | 0.00 | 0 | 0/20 |
| self-dict-group | v47 | 3.79 | 25.1 | 0.00 | 0 | 0/20 |
| self-many-group | DuckDB | 42.66 | 297.8 | 0.00 | 0 | 0/20 |
| self-many-group | publish-dense | 46.52 | 319.1 | 0.00 | 0 | 0/20 |
| self-many-group | exact-dense | 45.75 | 318.3 | 0.00 | 0 | 0/20 |
| self-many-group | publish-first | 46.19 | 316.0 | 0.00 | 0 | 0/20 |
| self-many-group | v47 | 46.65 | 318.1 | 0.00 | 0 | 0/20 |
| self-spread-group | DuckDB | 20.77 | 130.6 | 0.00 | 0 | 0/20 |
| self-spread-group | publish-dense | 12.76 | 85.1 | 0.00 | 0 | 0/20 |
| self-spread-group | exact-dense | 13.58 | 85.5 | 0.00 | 0 | 0/20 |
| self-spread-group | publish-first | 13.21 | 87.3 | 0.00 | 0 | 0/20 |
| self-spread-group | v47 | 13.02 | 85.6 | 0.00 | 0 | 0/20 |
| self-hot-group | DuckDB | 19.89 | 127.2 | 0.00 | 0 | 0/20 |
| self-hot-group | publish-dense | 13.61 | 94.2 | 0.00 | 0 | 0/20 |
| self-hot-group | exact-dense | 13.52 | 95.3 | 0.00 | 0 | 0/20 |
| self-hot-group | publish-first | 13.65 | 95.1 | 0.00 | 0 | 0/20 |
| self-hot-group | v47 | 13.32 | 93.6 | 0.00 | 0 | 0/20 |
| large-17-exact | DuckDB | 216.25 | 1665.0 | 0.00 | 0 | 0/20 |
| large-17-exact | publish-dense | 388.22 | 2904.5 | 0.00 | 0 | 0/20 |
| large-17-exact | exact-dense | 393.44 | 2911.4 | 0.00 | 0 | 0/20 |
| large-17-exact | publish-first | 410.09 | 3000.6 | 0.00 | 0 | 0/20 |
| large-17-exact | v47 | 383.25 | 2814.9 | 0.00 | 0 | 0/20 |
| large-12-exact | DuckDB | 140.65 | 1059.9 | 0.00 | 0 | 0/20 |
| large-12-exact | publish-dense | 211.52 | 1541.4 | 0.00 | 0 | 0/20 |
| large-12-exact | exact-dense | 218.44 | 1585.0 | 0.00 | 0 | 0/20 |
| large-12-exact | publish-first | 236.52 | 1669.6 | 0.00 | 0 | 0/20 |
| large-12-exact | v47 | 235.37 | 1669.8 | 0.00 | 0 | 0/20 |
| large-4-exact | DuckDB | 39.70 | 272.8 | 0.00 | 0 | 0/20 |
| large-4-exact | publish-dense | 43.32 | 304.1 | 0.00 | 0 | 0/20 |
| large-4-exact | exact-dense | 44.70 | 314.7 | 0.00 | 0 | 0/20 |
| large-4-exact | publish-first | 49.36 | 332.8 | 0.00 | 0 | 0/20 |
| large-4-exact | v47 | 49.89 | 335.8 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | DuckDB | 11.32 | 63.5 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | publish-dense | 7.81 | 44.9 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | exact-dense | 7.63 | 45.3 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | publish-first | 7.91 | 46.6 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | v47 | 8.05 | 44.7 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | DuckDB | 5.91 | 27.7 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | publish-dense | 4.57 | 26.8 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | exact-dense | 4.68 | 27.2 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | publish-first | 4.96 | 28.0 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | v47 | 4.83 | 27.1 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | DuckDB | 3.95 | 17.7 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | publish-dense | 3.80 | 22.6 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | exact-dense | 3.95 | 22.5 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | publish-first | 3.71 | 22.5 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | v47 | 3.87 | 22.7 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | DuckDB | 10.31 | 55.9 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | publish-dense | 7.16 | 40.1 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | exact-dense | 7.01 | 39.7 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | publish-first | 7.24 | 40.4 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | v47 | 7.07 | 40.1 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | DuckDB | 5.80 | 28.8 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | publish-dense | 4.75 | 27.3 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | exact-dense | 4.77 | 26.9 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | publish-first | 4.57 | 26.5 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | v47 | 4.65 | 26.5 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | DuckDB | 4.30 | 19.9 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | publish-dense | 3.97 | 22.2 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | exact-dense | 3.82 | 22.1 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | publish-first | 3.82 | 22.3 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | v47 | 4.03 | 22.2 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | DuckDB | 3.95 | 16.9 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | publish-dense | 3.63 | 20.2 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | exact-dense | 3.77 | 22.0 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | publish-first | 3.67 | 21.9 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | v47 | 3.61 | 21.5 | 0.00 | 0 | 0/20 |
| short-collisions-exact | DuckDB | 3.29 | 11.7 | 0.00 | 0 | 0/20 |
| short-collisions-exact | publish-dense | 2.88 | 15.8 | 0.00 | 0 | 0/20 |
| short-collisions-exact | exact-dense | 3.46 | 15.8 | 0.00 | 0 | 0/20 |
| short-collisions-exact | publish-first | 2.64 | 15.8 | 0.00 | 0 | 0/20 |
| short-collisions-exact | v47 | 2.68 | 15.8 | 0.00 | 0 | 0/20 |
| short-digits-exact | DuckDB | 3.78 | 14.5 | 0.00 | 0 | 0/20 |
| short-digits-exact | publish-dense | 2.63 | 14.6 | 0.00 | 0 | 0/20 |
| short-digits-exact | exact-dense | 2.55 | 14.6 | 0.00 | 0 | 0/20 |
| short-digits-exact | publish-first | 2.60 | 14.8 | 0.00 | 0 | 0/20 |
| short-digits-exact | v47 | 2.67 | 14.4 | 0.00 | 0 | 0/20 |
| short-be16-exact | DuckDB | 4.28 | 17.1 | 0.00 | 0 | 0/20 |
| short-be16-exact | publish-dense | 4.83 | 29.1 | 0.00 | 0 | 0/20 |
| short-be16-exact | exact-dense | 4.86 | 29.4 | 0.00 | 0 | 0/20 |
| short-be16-exact | publish-first | 4.85 | 29.6 | 0.00 | 0 | 0/20 |
| short-be16-exact | v47 | 4.85 | 29.8 | 0.00 | 0 | 0/20 |
| short-le3-exact | DuckDB | 3.51 | 14.1 | 0.00 | 0 | 0/20 |
| short-le3-exact | publish-dense | 1.58 | 7.6 | 0.00 | 0 | 0/20 |
| short-le3-exact | exact-dense | 1.53 | 7.6 | 0.00 | 0 | 0/20 |
| short-le3-exact | publish-first | 1.58 | 7.6 | 0.00 | 0 | 0/20 |
| short-le3-exact | v47 | 1.54 | 7.5 | 0.00 | 0 | 0/20 |
| short-be2-exact | DuckDB | 3.63 | 14.1 | 0.00 | 0 | 0/20 |
| short-be2-exact | publish-dense | 1.49 | 7.1 | 0.00 | 0 | 0/20 |
| short-be2-exact | exact-dense | 1.47 | 7.1 | 0.00 | 0 | 0/20 |
| short-be2-exact | publish-first | 1.50 | 7.3 | 0.00 | 0 | 0/20 |
| short-be2-exact | v47 | 1.52 | 7.2 | 0.00 | 0 | 0/20 |
| short-variable-exact | DuckDB | 4.14 | 17.5 | 0.00 | 0 | 0/20 |
| short-variable-exact | publish-dense | 3.73 | 21.7 | 0.00 | 0 | 0/20 |
| short-variable-exact | exact-dense | 3.63 | 21.0 | 0.00 | 0 | 0/20 |
| short-variable-exact | publish-first | 3.79 | 21.9 | 0.00 | 0 | 0/20 |
| short-variable-exact | v47 | 3.62 | 21.4 | 0.00 | 0 | 0/20 |
| self-spread-exact | DuckDB | 18.74 | 117.4 | 0.00 | 0 | 0/20 |
| self-spread-exact | publish-dense | 9.16 | 58.0 | 0.00 | 0 | 0/20 |
| self-spread-exact | exact-dense | 8.99 | 56.8 | 0.00 | 0 | 0/20 |
| self-spread-exact | publish-first | 8.83 | 55.3 | 0.00 | 0 | 0/20 |
| self-spread-exact | v47 | 9.05 | 56.7 | 0.00 | 0 | 0/20 |
| self-dict-exact | DuckDB | 5.10 | 25.8 | 0.00 | 0 | 0/20 |
| self-dict-exact | publish-dense | 2.29 | 12.6 | 0.00 | 0 | 0/20 |
| self-dict-exact | exact-dense | 2.18 | 12.4 | 0.00 | 0 | 0/20 |
| self-dict-exact | publish-first | 2.21 | 12.5 | 0.00 | 0 | 0/20 |
| self-dict-exact | v47 | 2.28 | 12.3 | 0.00 | 0 | 0/20 |
| self-many-exact | DuckDB | 37.59 | 261.9 | 0.00 | 0 | 0/20 |
| self-many-exact | publish-dense | 27.03 | 185.3 | 0.00 | 0 | 0/20 |
| self-many-exact | exact-dense | 27.54 | 186.5 | 0.00 | 0 | 0/20 |
| self-many-exact | publish-first | 30.34 | 206.6 | 0.00 | 0 | 0/20 |
| self-many-exact | v47 | 29.76 | 202.4 | 0.00 | 0 | 0/20 |
| self-hot-exact | DuckDB | 17.54 | 112.8 | 0.00 | 0 | 0/20 |
| self-hot-exact | publish-dense | 8.65 | 55.0 | 0.00 | 0 | 0/20 |
| self-hot-exact | exact-dense | 8.64 | 54.7 | 0.00 | 0 | 0/20 |
| self-hot-exact | publish-first | 8.85 | 56.2 | 0.00 | 0 | 0/20 |
| self-hot-exact | v47 | 8.65 | 55.3 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | DuckDB | 5.63 | 24.7 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | publish-dense | 1.32 | 5.5 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | exact-dense | 1.37 | 5.5 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | publish-first | 1.38 | 5.5 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | v47 | 1.37 | 5.5 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | DuckDB | 157.25 | 1063.0 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | publish-dense | 110.45 | 655.9 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | exact-dense | 108.46 | 666.5 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | publish-first | 120.45 | 709.3 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | v47 | 111.16 | 649.7 | 0.00 | 0 | 0/20 |
| exact-URL-8 | DuckDB | 150.15 | 1018.1 | 0.00 | 0 | 0/20 |
| exact-URL-8 | publish-dense | 104.76 | 634.6 | 0.00 | 0 | 0/20 |
| exact-URL-8 | exact-dense | 116.18 | 722.5 | 0.00 | 0 | 0/20 |
| exact-URL-8 | publish-first | 114.73 | 701.4 | 0.00 | 0 | 0/20 |
| exact-URL-8 | v47 | 107.75 | 643.3 | 0.00 | 0 | 0/20 |
| exact-Title-8 | DuckDB | 184.50 | 1258.5 | 0.00 | 0 | 0/20 |
| exact-Title-8 | publish-dense | 129.95 | 834.8 | 0.00 | 0 | 0/20 |
| exact-Title-8 | exact-dense | 124.88 | 741.5 | 0.00 | 0 | 0/20 |
| exact-Title-8 | publish-first | 124.54 | 770.0 | 0.00 | 0 | 0/20 |
| exact-Title-8 | v47 | 130.15 | 796.0 | 0.00 | 0 | 0/20 |
| top8 | DuckDB | 41.93 | 265.7 | 0.00 | 0 | 0/20 |
| top8 | publish-dense | 33.55 | 160.4 | 0.00 | 0 | 0/20 |
| top8 | exact-dense | 33.04 | 159.6 | 0.00 | 0 | 0/20 |
| top8 | publish-first | 32.57 | 157.2 | 0.00 | 0 | 0/20 |
| top8 | v47 | 33.31 | 161.7 | 0.00 | 0 | 0/20 |
| phrases8 | DuckDB | 37.96 | 238.3 | 0.00 | 0 | 0/20 |
| phrases8 | publish-dense | 27.82 | 147.1 | 0.00 | 0 | 0/20 |
| phrases8 | exact-dense | 28.13 | 151.9 | 0.00 | 0 | 0/20 |
| phrases8 | publish-first | 29.23 | 154.5 | 0.00 | 0 | 0/20 |
| phrases8 | v47 | 29.32 | 154.2 | 0.00 | 0 | 0/20 |
| report-Q15-100 | DuckDB | 643.08 | 4976.2 | 0.00 | 0 | 0/20 |
| report-Q15-100 | publish-dense | 430.90 | 3167.3 | 0.00 | 0 | 0/20 |
| report-Q15-100 | exact-dense | 392.62 | 2896.2 | 0.00 | 0 | 1/20 |
| report-Q15-100 | publish-first | 419.51 | 3051.8 | 0.00 | 0 | 0/20 |
| report-Q15-100 | v47 | 414.85 | 3012.7 | 0.00 | 0 | 1/20 |

[publish48-b](publish48-b-stats.csv)
