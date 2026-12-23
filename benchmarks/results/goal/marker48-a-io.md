### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 60.98 | 236.4 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | exact-slim | 27.71 | 126.7 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | exact-sign | 27.86 | 128.4 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | exact-dense | 28.13 | 128.7 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v47 | 27.66 | 125.5 | 0.00 | 0 | 0/20 |
| Q5 distinct users | DuckDB | 309.02 | 2372.9 | 0.00 | 0 | 0/20 |
| Q5 distinct users | exact-slim | 108.23 | 734.6 | 0.00 | 0 | 0/20 |
| Q5 distinct users | exact-sign | 107.90 | 732.2 | 0.00 | 0 | 0/20 |
| Q5 distinct users | exact-dense | 107.93 | 726.4 | 0.00 | 0 | 0/20 |
| Q5 distinct users | v47 | 108.18 | 742.3 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 409.15 | 3126.5 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | exact-slim | 242.19 | 1765.2 | 0.00 | 0 | 7/20 |
| Q6 distinct phrases | exact-sign | 253.58 | 1830.1 | 0.00 | 0 | 3/20 |
| Q6 distinct phrases | exact-dense | 262.28 | 1920.8 | 0.00 | 0 | 7/20 |
| Q6 distinct phrases | v47 | 252.19 | 1791.3 | 0.00 | 0 | 7/20 |
| Q13 phrase ranking | DuckDB | 401.86 | 3077.2 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | exact-slim | 255.00 | 1853.3 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | exact-sign | 261.30 | 1890.6 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | exact-dense | 276.04 | 2011.3 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | v47 | 266.64 | 1937.4 | 0.00 | 0 | 0/20 |
| report-Q15-100 | DuckDB | 605.58 | 4689.2 | 0.00 | 0 | 0/20 |
| report-Q15-100 | exact-slim | 360.23 | 2619.6 | 0.00 | 0 | 0/20 |
| report-Q15-100 | exact-sign | 386.72 | 2835.8 | 0.00 | 0 | 0/20 |
| report-Q15-100 | exact-dense | 364.82 | 2661.3 | 0.00 | 0 | 0/20 |
| report-Q15-100 | v47 | 359.40 | 2620.8 | 0.00 | 0 | 0/20 |
| phrases8 | DuckDB | 36.78 | 229.8 | 0.00 | 0 | 0/20 |
| phrases8 | exact-slim | 27.88 | 148.6 | 0.00 | 0 | 0/20 |
| phrases8 | exact-sign | 27.47 | 150.2 | 0.00 | 0 | 0/20 |
| phrases8 | exact-dense | 27.76 | 146.2 | 0.00 | 0 | 0/20 |
| phrases8 | v47 | 28.40 | 149.1 | 0.00 | 0 | 0/20 |
| top8 | DuckDB | 39.87 | 253.7 | 0.00 | 0 | 0/20 |
| top8 | exact-slim | 32.70 | 159.1 | 0.00 | 0 | 0/20 |
| top8 | exact-sign | 32.69 | 158.4 | 0.00 | 0 | 0/20 |
| top8 | exact-dense | 32.63 | 156.0 | 0.00 | 0 | 0/20 |
| top8 | v47 | 32.56 | 156.0 | 0.00 | 0 | 0/20 |
| exact-Title-8 | DuckDB | 174.85 | 1173.6 | 0.00 | 0 | 0/20 |
| exact-Title-8 | exact-slim | 131.86 | 812.8 | 0.00 | 0 | 0/20 |
| exact-Title-8 | exact-sign | 123.02 | 780.2 | 0.00 | 0 | 0/20 |
| exact-Title-8 | exact-dense | 119.13 | 745.0 | 0.00 | 0 | 0/20 |
| exact-Title-8 | v47 | 123.23 | 755.1 | 0.00 | 0 | 0/20 |
| exact-URL-8 | DuckDB | 180.85 | 1259.7 | 0.00 | 0 | 0/20 |
| exact-URL-8 | exact-slim | 129.44 | 724.2 | 0.00 | 0 | 0/20 |
| exact-URL-8 | exact-sign | 120.29 | 736.2 | 0.00 | 0 | 0/20 |
| exact-URL-8 | exact-dense | 123.87 | 766.4 | 0.00 | 0 | 0/20 |
| exact-URL-8 | v47 | 123.01 | 742.2 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | DuckDB | 154.73 | 1092.5 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | exact-slim | 124.55 | 790.1 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | exact-sign | 116.38 | 709.7 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | exact-dense | 115.25 | 698.1 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | v47 | 128.75 | 724.2 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | DuckDB | 6.38 | 27.3 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | exact-slim | 1.45 | 6.0 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | exact-sign | 1.46 | 5.9 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | exact-dense | 1.39 | 5.8 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | v47 | 1.45 | 5.8 | 0.00 | 0 | 0/20 |
| self-hot-exact | DuckDB | 19.24 | 125.3 | 0.00 | 0 | 0/20 |
| self-hot-exact | exact-slim | 9.36 | 58.5 | 0.00 | 0 | 0/20 |
| self-hot-exact | exact-sign | 9.10 | 57.4 | 0.00 | 0 | 0/20 |
| self-hot-exact | exact-dense | 8.82 | 56.2 | 0.00 | 0 | 0/20 |
| self-hot-exact | v47 | 8.80 | 56.5 | 0.00 | 0 | 0/20 |
| self-many-exact | DuckDB | 37.08 | 249.6 | 0.00 | 0 | 0/20 |
| self-many-exact | exact-slim | 30.84 | 208.2 | 0.00 | 0 | 0/20 |
| self-many-exact | exact-sign | 29.26 | 201.2 | 0.00 | 0 | 0/20 |
| self-many-exact | exact-dense | 27.10 | 187.3 | 0.00 | 0 | 0/20 |
| self-many-exact | v47 | 30.17 | 205.9 | 0.00 | 0 | 0/20 |
| self-dict-exact | DuckDB | 5.32 | 26.9 | 0.00 | 0 | 0/20 |
| self-dict-exact | exact-slim | 2.59 | 13.2 | 0.00 | 0 | 0/20 |
| self-dict-exact | exact-sign | 2.58 | 13.6 | 0.00 | 0 | 0/20 |
| self-dict-exact | exact-dense | 2.52 | 13.1 | 0.00 | 0 | 0/20 |
| self-dict-exact | v47 | 2.50 | 13.4 | 0.00 | 0 | 0/20 |
| self-spread-exact | DuckDB | 18.00 | 114.4 | 0.00 | 0 | 0/20 |
| self-spread-exact | exact-slim | 8.73 | 54.9 | 0.00 | 0 | 0/20 |
| self-spread-exact | exact-sign | 8.70 | 54.8 | 0.00 | 0 | 0/20 |
| self-spread-exact | exact-dense | 8.70 | 55.3 | 0.00 | 0 | 0/20 |
| self-spread-exact | v47 | 8.70 | 55.1 | 0.00 | 0 | 0/20 |
| short-variable-exact | DuckDB | 4.91 | 20.1 | 0.00 | 0 | 0/20 |
| short-variable-exact | exact-slim | 4.31 | 22.6 | 0.00 | 0 | 0/20 |
| short-variable-exact | exact-sign | 4.03 | 22.6 | 0.00 | 0 | 0/20 |
| short-variable-exact | exact-dense | 4.19 | 23.9 | 0.00 | 0 | 0/20 |
| short-variable-exact | v47 | 4.23 | 23.5 | 0.00 | 0 | 0/20 |
| short-be2-exact | DuckDB | 4.00 | 16.0 | 0.00 | 0 | 0/20 |
| short-be2-exact | exact-slim | 1.78 | 7.8 | 0.00 | 0 | 0/20 |
| short-be2-exact | exact-sign | 1.71 | 7.8 | 0.00 | 0 | 0/20 |
| short-be2-exact | exact-dense | 1.57 | 7.3 | 0.00 | 0 | 0/20 |
| short-be2-exact | v47 | 1.57 | 7.6 | 0.00 | 0 | 0/20 |
| short-le3-exact | DuckDB | 4.07 | 16.5 | 0.00 | 0 | 0/20 |
| short-le3-exact | exact-slim | 1.63 | 8.0 | 0.00 | 0 | 0/20 |
| short-le3-exact | exact-sign | 1.65 | 8.1 | 0.00 | 0 | 0/20 |
| short-le3-exact | exact-dense | 1.80 | 8.3 | 0.00 | 0 | 0/20 |
| short-le3-exact | v47 | 1.70 | 8.2 | 0.00 | 0 | 0/20 |
| short-be16-exact | DuckDB | 4.18 | 17.5 | 0.00 | 0 | 0/20 |
| short-be16-exact | exact-slim | 4.92 | 30.1 | 0.00 | 0 | 0/20 |
| short-be16-exact | exact-sign | 4.81 | 27.8 | 0.00 | 0 | 0/20 |
| short-be16-exact | exact-dense | 4.88 | 27.8 | 0.00 | 0 | 0/20 |
| short-be16-exact | v47 | 4.97 | 29.7 | 0.00 | 0 | 0/20 |
| short-digits-exact | DuckDB | 3.85 | 14.9 | 0.00 | 0 | 0/20 |
| short-digits-exact | exact-slim | 2.64 | 14.6 | 0.00 | 0 | 0/20 |
| short-digits-exact | exact-sign | 2.68 | 15.1 | 0.00 | 0 | 0/20 |
| short-digits-exact | exact-dense | 2.64 | 14.2 | 0.00 | 0 | 0/20 |
| short-digits-exact | v47 | 2.54 | 14.5 | 0.00 | 0 | 0/20 |
| short-collisions-exact | DuckDB | 2.97 | 11.0 | 0.00 | 0 | 0/20 |
| short-collisions-exact | exact-slim | 2.51 | 15.4 | 0.00 | 0 | 0/20 |
| short-collisions-exact | exact-sign | 2.59 | 15.5 | 0.00 | 0 | 0/20 |
| short-collisions-exact | exact-dense | 2.59 | 15.5 | 0.00 | 0 | 0/20 |
| short-collisions-exact | v47 | 2.58 | 15.5 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | DuckDB | 3.96 | 16.9 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | exact-slim | 3.61 | 21.0 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | exact-sign | 3.69 | 21.3 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | exact-dense | 3.57 | 21.6 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | v47 | 3.61 | 21.7 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | DuckDB | 4.30 | 20.0 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | exact-slim | 3.80 | 21.8 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | exact-sign | 3.84 | 22.2 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | exact-dense | 3.97 | 22.6 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | v47 | 3.81 | 22.2 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | DuckDB | 5.75 | 28.4 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | exact-slim | 4.83 | 26.1 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | exact-sign | 4.58 | 25.3 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | exact-dense | 4.66 | 26.4 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | v47 | 4.75 | 26.1 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | DuckDB | 10.00 | 56.3 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | exact-slim | 7.04 | 39.4 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | exact-sign | 7.03 | 39.1 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | exact-dense | 6.89 | 39.0 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | v47 | 7.05 | 39.0 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | DuckDB | 4.38 | 18.7 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | exact-slim | 4.21 | 23.2 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | exact-sign | 4.14 | 22.7 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | exact-dense | 3.97 | 23.1 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | v47 | 3.85 | 23.6 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | DuckDB | 6.43 | 31.5 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | exact-slim | 5.44 | 30.7 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | exact-sign | 5.23 | 29.7 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | exact-dense | 5.54 | 32.3 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | v47 | 5.27 | 31.1 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | DuckDB | 10.77 | 59.1 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | exact-slim | 7.50 | 42.9 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | exact-sign | 7.55 | 42.8 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | exact-dense | 7.33 | 42.6 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | v47 | 7.34 | 41.9 | 0.00 | 0 | 0/20 |
| large-4-exact | DuckDB | 40.54 | 277.1 | 0.00 | 0 | 0/20 |
| large-4-exact | exact-slim | 50.85 | 334.7 | 0.00 | 0 | 0/20 |
| large-4-exact | exact-sign | 50.61 | 333.2 | 0.00 | 0 | 0/20 |
| large-4-exact | exact-dense | 45.59 | 311.6 | 0.00 | 0 | 0/20 |
| large-4-exact | v47 | 52.55 | 340.1 | 0.00 | 0 | 0/20 |
| large-12-exact | DuckDB | 131.89 | 992.7 | 0.00 | 0 | 0/20 |
| large-12-exact | exact-slim | 228.20 | 1625.2 | 0.00 | 0 | 0/20 |
| large-12-exact | exact-sign | 228.51 | 1620.0 | 0.00 | 0 | 0/20 |
| large-12-exact | exact-dense | 215.16 | 1595.6 | 0.00 | 0 | 0/20 |
| large-12-exact | v47 | 259.49 | 1849.1 | 0.00 | 0 | 0/20 |
| large-17-exact | DuckDB | 203.84 | 1565.7 | 0.00 | 0 | 0/20 |
| large-17-exact | exact-slim | 358.68 | 2624.9 | 0.00 | 0 | 0/20 |
| large-17-exact | exact-sign | 388.43 | 2830.7 | 0.00 | 0 | 0/20 |
| large-17-exact | exact-dense | 323.54 | 2421.5 | 0.00 | 0 | 0/20 |
| large-17-exact | v47 | 381.53 | 2779.6 | 0.00 | 0 | 0/20 |

[marker48-a](marker48-a-stats.csv)
