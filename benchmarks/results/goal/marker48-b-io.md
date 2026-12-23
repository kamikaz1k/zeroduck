### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 59.81 | 244.1 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | exact-dense | 27.43 | 126.2 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | exact-sign | 26.69 | 122.5 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | exact-slim | 26.83 | 125.5 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v47 | 27.36 | 127.9 | 0.00 | 0 | 0/20 |
| Q5 distinct users | DuckDB | 317.90 | 2466.1 | 0.00 | 0 | 0/20 |
| Q5 distinct users | exact-dense | 103.30 | 709.2 | 0.00 | 0 | 0/20 |
| Q5 distinct users | exact-sign | 109.12 | 739.0 | 0.00 | 0 | 0/20 |
| Q5 distinct users | exact-slim | 111.55 | 762.5 | 0.00 | 0 | 0/20 |
| Q5 distinct users | v47 | 112.16 | 770.0 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 421.25 | 3234.1 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | exact-dense | 253.50 | 1834.7 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | exact-sign | 243.22 | 1777.0 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | exact-slim | 244.43 | 1769.0 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v47 | 249.51 | 1776.2 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | DuckDB | 451.13 | 3481.4 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | exact-dense | 258.33 | 1860.5 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | exact-sign | 269.14 | 1943.8 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | exact-slim | 258.70 | 1866.3 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | v47 | 269.22 | 1909.7 | 0.00 | 0 | 0/20 |
| large-17-exact | DuckDB | 209.31 | 1619.4 | 0.00 | 0 | 0/20 |
| large-17-exact | exact-dense | 335.75 | 2519.6 | 0.00 | 0 | 0/20 |
| large-17-exact | exact-sign | 347.01 | 2538.7 | 0.00 | 0 | 0/20 |
| large-17-exact | exact-slim | 358.23 | 2613.0 | 0.00 | 0 | 0/20 |
| large-17-exact | v47 | 367.81 | 2700.8 | 0.00 | 0 | 0/20 |
| large-12-exact | DuckDB | 119.35 | 904.8 | 0.00 | 0 | 0/20 |
| large-12-exact | exact-dense | 211.97 | 1541.0 | 0.00 | 0 | 0/20 |
| large-12-exact | exact-sign | 231.63 | 1638.3 | 0.00 | 0 | 0/20 |
| large-12-exact | exact-slim | 225.04 | 1598.7 | 0.00 | 0 | 0/20 |
| large-12-exact | v47 | 224.64 | 1589.1 | 0.00 | 0 | 0/20 |
| large-4-exact | DuckDB | 39.52 | 270.5 | 0.00 | 0 | 0/20 |
| large-4-exact | exact-dense | 45.48 | 312.2 | 0.00 | 0 | 0/20 |
| large-4-exact | exact-sign | 53.10 | 338.3 | 0.00 | 0 | 0/20 |
| large-4-exact | exact-slim | 52.15 | 339.5 | 0.00 | 0 | 0/20 |
| large-4-exact | v47 | 51.42 | 336.8 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | DuckDB | 10.89 | 57.1 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | exact-dense | 7.31 | 42.8 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | exact-sign | 7.41 | 42.8 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | exact-slim | 7.24 | 42.3 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | v47 | 7.39 | 42.9 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | DuckDB | 5.90 | 29.4 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | exact-dense | 4.60 | 26.2 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | exact-sign | 4.78 | 26.6 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | exact-slim | 4.87 | 27.6 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | v47 | 4.80 | 27.4 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | DuckDB | 4.29 | 18.7 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | exact-dense | 4.13 | 24.3 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | exact-sign | 3.91 | 23.1 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | exact-slim | 4.08 | 21.8 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | v47 | 4.05 | 23.1 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | DuckDB | 10.58 | 58.5 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | exact-dense | 7.04 | 40.1 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | exact-sign | 7.18 | 40.1 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | exact-slim | 7.26 | 40.9 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | v47 | 7.20 | 39.7 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | DuckDB | 5.73 | 27.3 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | exact-dense | 4.62 | 26.0 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | exact-sign | 4.77 | 25.7 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | exact-slim | 4.65 | 25.9 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | v47 | 4.84 | 26.7 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | DuckDB | 4.21 | 20.0 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | exact-dense | 3.90 | 21.5 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | exact-sign | 3.85 | 21.9 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | exact-slim | 4.01 | 22.5 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | v47 | 3.84 | 20.6 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | DuckDB | 4.07 | 17.3 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | exact-dense | 3.60 | 20.0 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | exact-sign | 3.81 | 22.3 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | exact-slim | 3.63 | 21.8 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | v47 | 3.64 | 22.0 | 0.00 | 0 | 0/20 |
| short-collisions-exact | DuckDB | 3.10 | 11.2 | 0.00 | 0 | 0/20 |
| short-collisions-exact | exact-dense | 2.59 | 15.6 | 0.00 | 0 | 0/20 |
| short-collisions-exact | exact-sign | 2.64 | 15.7 | 0.00 | 0 | 0/20 |
| short-collisions-exact | exact-slim | 2.61 | 15.7 | 0.00 | 0 | 0/20 |
| short-collisions-exact | v47 | 2.54 | 15.6 | 0.00 | 0 | 0/20 |
| short-digits-exact | DuckDB | 3.85 | 15.2 | 0.00 | 0 | 0/20 |
| short-digits-exact | exact-dense | 2.74 | 14.4 | 0.00 | 0 | 0/20 |
| short-digits-exact | exact-sign | 2.71 | 14.5 | 0.00 | 0 | 0/20 |
| short-digits-exact | exact-slim | 2.74 | 14.7 | 0.00 | 0 | 0/20 |
| short-digits-exact | v47 | 2.71 | 14.3 | 0.00 | 0 | 0/20 |
| short-be16-exact | DuckDB | 4.22 | 17.1 | 0.00 | 0 | 0/20 |
| short-be16-exact | exact-dense | 4.96 | 29.9 | 0.00 | 0 | 0/20 |
| short-be16-exact | exact-sign | 4.79 | 28.5 | 0.00 | 0 | 0/20 |
| short-be16-exact | exact-slim | 4.80 | 28.4 | 0.00 | 0 | 0/20 |
| short-be16-exact | v47 | 4.85 | 29.8 | 0.00 | 0 | 0/20 |
| short-le3-exact | DuckDB | 3.60 | 14.5 | 0.00 | 0 | 0/20 |
| short-le3-exact | exact-dense | 1.51 | 7.3 | 0.00 | 0 | 0/20 |
| short-le3-exact | exact-sign | 1.56 | 7.6 | 0.00 | 0 | 0/20 |
| short-le3-exact | exact-slim | 1.57 | 7.5 | 0.00 | 0 | 0/20 |
| short-le3-exact | v47 | 1.60 | 7.6 | 0.00 | 0 | 0/20 |
| short-be2-exact | DuckDB | 3.68 | 15.1 | 0.00 | 0 | 0/20 |
| short-be2-exact | exact-dense | 1.45 | 7.1 | 0.00 | 0 | 0/20 |
| short-be2-exact | exact-sign | 1.48 | 7.2 | 0.00 | 0 | 0/20 |
| short-be2-exact | exact-slim | 1.65 | 7.2 | 0.00 | 0 | 0/20 |
| short-be2-exact | v47 | 1.50 | 7.4 | 0.00 | 0 | 0/20 |
| short-variable-exact | DuckDB | 4.75 | 20.3 | 0.00 | 0 | 0/20 |
| short-variable-exact | exact-dense | 3.96 | 22.7 | 0.00 | 0 | 0/20 |
| short-variable-exact | exact-sign | 3.99 | 22.7 | 0.00 | 0 | 0/20 |
| short-variable-exact | exact-slim | 3.89 | 22.6 | 0.00 | 0 | 0/20 |
| short-variable-exact | v47 | 4.03 | 22.1 | 0.00 | 0 | 0/20 |
| self-spread-exact | DuckDB | 17.42 | 113.0 | 0.00 | 0 | 0/20 |
| self-spread-exact | exact-dense | 8.69 | 54.6 | 0.00 | 0 | 0/20 |
| self-spread-exact | exact-sign | 8.67 | 54.6 | 0.00 | 0 | 0/20 |
| self-spread-exact | exact-slim | 8.69 | 55.2 | 0.00 | 0 | 0/20 |
| self-spread-exact | v47 | 8.75 | 54.6 | 0.00 | 0 | 0/20 |
| self-dict-exact | DuckDB | 5.02 | 25.5 | 0.00 | 0 | 0/20 |
| self-dict-exact | exact-dense | 2.45 | 13.0 | 0.00 | 0 | 0/20 |
| self-dict-exact | exact-sign | 2.45 | 12.9 | 0.00 | 0 | 0/20 |
| self-dict-exact | exact-slim | 2.38 | 12.5 | 0.00 | 0 | 0/20 |
| self-dict-exact | v47 | 2.33 | 12.8 | 0.00 | 0 | 0/20 |
| self-many-exact | DuckDB | 36.16 | 247.2 | 0.00 | 0 | 0/20 |
| self-many-exact | exact-dense | 26.19 | 177.2 | 0.00 | 0 | 0/20 |
| self-many-exact | exact-sign | 28.34 | 197.8 | 0.00 | 0 | 0/20 |
| self-many-exact | exact-slim | 28.70 | 200.8 | 0.00 | 0 | 0/20 |
| self-many-exact | v47 | 28.11 | 195.8 | 0.00 | 0 | 0/20 |
| self-hot-exact | DuckDB | 17.95 | 112.7 | 0.00 | 0 | 0/20 |
| self-hot-exact | exact-dense | 8.75 | 57.2 | 0.00 | 0 | 0/20 |
| self-hot-exact | exact-sign | 8.94 | 58.1 | 0.00 | 0 | 0/20 |
| self-hot-exact | exact-slim | 9.41 | 57.2 | 0.00 | 0 | 0/20 |
| self-hot-exact | v47 | 8.78 | 58.3 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | DuckDB | 5.34 | 23.8 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | exact-dense | 1.30 | 5.4 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | exact-sign | 1.34 | 5.4 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | exact-slim | 1.32 | 5.4 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | v47 | 1.30 | 5.4 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | DuckDB | 154.40 | 1042.1 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | exact-dense | 107.55 | 629.9 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | exact-sign | 110.03 | 670.2 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | exact-slim | 113.63 | 654.1 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | v47 | 114.76 | 675.8 | 0.00 | 0 | 0/20 |
| exact-URL-8 | DuckDB | 165.19 | 1092.2 | 0.00 | 0 | 0/20 |
| exact-URL-8 | exact-dense | 123.60 | 704.7 | 0.00 | 0 | 0/20 |
| exact-URL-8 | exact-sign | 108.13 | 647.0 | 0.00 | 0 | 0/20 |
| exact-URL-8 | exact-slim | 108.44 | 674.1 | 0.00 | 0 | 0/20 |
| exact-URL-8 | v47 | 109.00 | 655.0 | 0.00 | 0 | 0/20 |
| exact-Title-8 | DuckDB | 175.47 | 1196.6 | 0.00 | 0 | 0/20 |
| exact-Title-8 | exact-dense | 126.62 | 778.9 | 0.00 | 0 | 0/20 |
| exact-Title-8 | exact-sign | 124.92 | 768.0 | 0.00 | 0 | 0/20 |
| exact-Title-8 | exact-slim | 125.73 | 771.3 | 0.00 | 0 | 0/20 |
| exact-Title-8 | v47 | 122.82 | 745.1 | 0.00 | 0 | 0/20 |
| top8 | DuckDB | 45.61 | 297.6 | 0.00 | 0 | 0/20 |
| top8 | exact-dense | 34.02 | 168.0 | 0.00 | 0 | 0/20 |
| top8 | exact-sign | 35.57 | 172.0 | 0.00 | 0 | 0/20 |
| top8 | exact-slim | 34.31 | 167.5 | 0.00 | 0 | 0/20 |
| top8 | v47 | 33.72 | 170.4 | 0.00 | 0 | 0/20 |
| phrases8 | DuckDB | 37.39 | 239.4 | 0.00 | 0 | 0/20 |
| phrases8 | exact-dense | 27.80 | 149.3 | 0.00 | 0 | 0/20 |
| phrases8 | exact-sign | 28.12 | 150.7 | 0.00 | 0 | 0/20 |
| phrases8 | exact-slim | 28.33 | 151.6 | 0.00 | 0 | 0/20 |
| phrases8 | v47 | 29.18 | 154.5 | 0.00 | 0 | 0/20 |
| report-Q15-100 | DuckDB | 655.88 | 5023.9 | 0.00 | 0 | 1/20 |
| report-Q15-100 | exact-dense | 398.54 | 2946.7 | 0.00 | 0 | 0/20 |
| report-Q15-100 | exact-sign | 365.69 | 2670.2 | 0.00 | 0 | 1/20 |
| report-Q15-100 | exact-slim | 429.15 | 3165.7 | 0.00 | 0 | 0/20 |
| report-Q15-100 | v47 | 392.88 | 2808.3 | 0.00 | 0 | 1/20 |

[marker48-b](marker48-b-stats.csv)
