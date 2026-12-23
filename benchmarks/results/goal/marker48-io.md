### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 60.52 | 239.1 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | exact-slim | 27.07 | 126.0 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | exact-sign | 26.84 | 123.1 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | exact-dense | 27.75 | 127.4 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | v47 | 27.57 | 126.4 | 0.00 | 0 | 0/40 |
| Q5 distinct users | DuckDB | 312.22 | 2400.4 | 0.00 | 0 | 0/40 |
| Q5 distinct users | exact-slim | 108.47 | 743.7 | 0.00 | 0 | 0/40 |
| Q5 distinct users | exact-sign | 108.39 | 732.2 | 0.00 | 0 | 0/40 |
| Q5 distinct users | exact-dense | 103.67 | 711.7 | 0.00 | 0 | 0/40 |
| Q5 distinct users | v47 | 110.23 | 758.1 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | DuckDB | 418.46 | 3205.5 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | exact-slim | 243.51 | 1768.6 | 0.00 | 0 | 7/40 |
| Q6 distinct phrases | exact-sign | 249.48 | 1819.4 | 0.00 | 0 | 3/40 |
| Q6 distinct phrases | exact-dense | 259.94 | 1894.4 | 0.00 | 0 | 7/40 |
| Q6 distinct phrases | v47 | 250.18 | 1791.3 | 0.00 | 0 | 7/40 |
| Q13 phrase ranking | DuckDB | 423.75 | 3218.8 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | exact-slim | 255.19 | 1860.3 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | exact-sign | 267.36 | 1924.6 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | exact-dense | 264.19 | 1932.5 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | v47 | 267.60 | 1914.1 | 0.00 | 0 | 0/40 |
| report-Q15-100 | DuckDB | 626.55 | 4798.6 | 0.00 | 0 | 1/40 |
| report-Q15-100 | exact-slim | 372.64 | 2748.9 | 0.00 | 0 | 0/40 |
| report-Q15-100 | exact-sign | 374.24 | 2692.4 | 0.00 | 0 | 1/40 |
| report-Q15-100 | exact-dense | 387.80 | 2849.1 | 0.00 | 0 | 0/40 |
| report-Q15-100 | v47 | 378.26 | 2759.9 | 0.00 | 0 | 1/40 |
| phrases8 | DuckDB | 37.18 | 234.3 | 0.00 | 0 | 0/40 |
| phrases8 | exact-slim | 28.16 | 150.2 | 0.00 | 0 | 0/40 |
| phrases8 | exact-sign | 27.82 | 150.4 | 0.00 | 0 | 0/40 |
| phrases8 | exact-dense | 27.78 | 147.2 | 0.00 | 0 | 0/40 |
| phrases8 | v47 | 28.98 | 152.1 | 0.00 | 0 | 0/40 |
| top8 | DuckDB | 42.32 | 264.4 | 0.00 | 0 | 0/40 |
| top8 | exact-slim | 33.78 | 161.8 | 0.00 | 0 | 0/40 |
| top8 | exact-sign | 33.18 | 163.2 | 0.00 | 0 | 0/40 |
| top8 | exact-dense | 33.06 | 158.4 | 0.00 | 0 | 0/40 |
| top8 | v47 | 33.16 | 160.8 | 0.00 | 0 | 0/40 |
| exact-Title-8 | DuckDB | 175.05 | 1182.8 | 0.00 | 0 | 0/40 |
| exact-Title-8 | exact-slim | 126.10 | 774.1 | 0.00 | 0 | 0/40 |
| exact-Title-8 | exact-sign | 124.92 | 777.1 | 0.00 | 0 | 0/40 |
| exact-Title-8 | exact-dense | 122.42 | 765.0 | 0.00 | 0 | 0/40 |
| exact-Title-8 | v47 | 122.87 | 750.3 | 0.00 | 0 | 0/40 |
| exact-URL-8 | DuckDB | 173.30 | 1194.7 | 0.00 | 0 | 0/40 |
| exact-URL-8 | exact-slim | 120.43 | 708.4 | 0.00 | 0 | 0/40 |
| exact-URL-8 | exact-sign | 113.04 | 673.3 | 0.00 | 0 | 0/40 |
| exact-URL-8 | exact-dense | 123.87 | 739.3 | 0.00 | 0 | 0/40 |
| exact-URL-8 | v47 | 117.02 | 712.2 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | DuckDB | 154.73 | 1060.5 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | exact-slim | 120.56 | 707.0 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | exact-sign | 112.21 | 680.6 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | exact-dense | 109.84 | 646.6 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | v47 | 117.43 | 692.9 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | DuckDB | 5.71 | 25.2 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | exact-slim | 1.37 | 5.5 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | exact-sign | 1.39 | 5.7 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | exact-dense | 1.36 | 5.6 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | v47 | 1.33 | 5.6 | 0.00 | 0 | 0/40 |
| self-hot-exact | DuckDB | 18.18 | 114.0 | 0.00 | 0 | 0/40 |
| self-hot-exact | exact-slim | 9.36 | 57.4 | 0.00 | 0 | 0/40 |
| self-hot-exact | exact-sign | 8.97 | 57.6 | 0.00 | 0 | 0/40 |
| self-hot-exact | exact-dense | 8.78 | 56.4 | 0.00 | 0 | 0/40 |
| self-hot-exact | v47 | 8.78 | 57.3 | 0.00 | 0 | 0/40 |
| self-many-exact | DuckDB | 36.30 | 247.4 | 0.00 | 0 | 0/40 |
| self-many-exact | exact-slim | 29.92 | 201.1 | 0.00 | 0 | 0/40 |
| self-many-exact | exact-sign | 28.82 | 199.3 | 0.00 | 0 | 0/40 |
| self-many-exact | exact-dense | 26.79 | 180.9 | 0.00 | 0 | 0/40 |
| self-many-exact | v47 | 28.27 | 196.3 | 0.00 | 0 | 0/40 |
| self-dict-exact | DuckDB | 5.16 | 26.0 | 0.00 | 0 | 0/40 |
| self-dict-exact | exact-slim | 2.45 | 13.1 | 0.00 | 0 | 0/40 |
| self-dict-exact | exact-sign | 2.48 | 13.1 | 0.00 | 0 | 0/40 |
| self-dict-exact | exact-dense | 2.46 | 13.1 | 0.00 | 0 | 0/40 |
| self-dict-exact | v47 | 2.46 | 12.9 | 0.00 | 0 | 0/40 |
| self-spread-exact | DuckDB | 17.78 | 113.7 | 0.00 | 0 | 0/40 |
| self-spread-exact | exact-slim | 8.72 | 55.0 | 0.00 | 0 | 0/40 |
| self-spread-exact | exact-sign | 8.68 | 54.7 | 0.00 | 0 | 0/40 |
| self-spread-exact | exact-dense | 8.69 | 54.8 | 0.00 | 0 | 0/40 |
| self-spread-exact | v47 | 8.71 | 54.8 | 0.00 | 0 | 0/40 |
| short-variable-exact | DuckDB | 4.87 | 20.2 | 0.00 | 0 | 0/40 |
| short-variable-exact | exact-slim | 4.09 | 22.6 | 0.00 | 0 | 0/40 |
| short-variable-exact | exact-sign | 4.02 | 22.7 | 0.00 | 0 | 0/40 |
| short-variable-exact | exact-dense | 4.14 | 22.9 | 0.00 | 0 | 0/40 |
| short-variable-exact | v47 | 4.11 | 23.2 | 0.00 | 0 | 0/40 |
| short-be2-exact | DuckDB | 3.78 | 15.8 | 0.00 | 0 | 0/40 |
| short-be2-exact | exact-slim | 1.67 | 7.5 | 0.00 | 0 | 0/40 |
| short-be2-exact | exact-sign | 1.65 | 7.7 | 0.00 | 0 | 0/40 |
| short-be2-exact | exact-dense | 1.52 | 7.2 | 0.00 | 0 | 0/40 |
| short-be2-exact | v47 | 1.53 | 7.5 | 0.00 | 0 | 0/40 |
| short-le3-exact | DuckDB | 3.83 | 15.5 | 0.00 | 0 | 0/40 |
| short-le3-exact | exact-slim | 1.59 | 7.8 | 0.00 | 0 | 0/40 |
| short-le3-exact | exact-sign | 1.61 | 7.9 | 0.00 | 0 | 0/40 |
| short-le3-exact | exact-dense | 1.64 | 7.6 | 0.00 | 0 | 0/40 |
| short-le3-exact | v47 | 1.65 | 7.9 | 0.00 | 0 | 0/40 |
| short-be16-exact | DuckDB | 4.18 | 17.2 | 0.00 | 0 | 0/40 |
| short-be16-exact | exact-slim | 4.90 | 29.7 | 0.00 | 0 | 0/40 |
| short-be16-exact | exact-sign | 4.81 | 28.0 | 0.00 | 0 | 0/40 |
| short-be16-exact | exact-dense | 4.93 | 29.0 | 0.00 | 0 | 0/40 |
| short-be16-exact | v47 | 4.91 | 29.7 | 0.00 | 0 | 0/40 |
| short-digits-exact | DuckDB | 3.85 | 15.0 | 0.00 | 0 | 0/40 |
| short-digits-exact | exact-slim | 2.67 | 14.6 | 0.00 | 0 | 0/40 |
| short-digits-exact | exact-sign | 2.71 | 14.8 | 0.00 | 0 | 0/40 |
| short-digits-exact | exact-dense | 2.68 | 14.3 | 0.00 | 0 | 0/40 |
| short-digits-exact | v47 | 2.60 | 14.3 | 0.00 | 0 | 0/40 |
| short-collisions-exact | DuckDB | 3.05 | 11.1 | 0.00 | 0 | 0/40 |
| short-collisions-exact | exact-slim | 2.54 | 15.5 | 0.00 | 0 | 0/40 |
| short-collisions-exact | exact-sign | 2.62 | 15.6 | 0.00 | 0 | 0/40 |
| short-collisions-exact | exact-dense | 2.59 | 15.5 | 0.00 | 0 | 0/40 |
| short-collisions-exact | v47 | 2.56 | 15.6 | 0.00 | 0 | 0/40 |
| equal-none-small-exact | DuckDB | 3.99 | 17.2 | 0.00 | 0 | 0/40 |
| equal-none-small-exact | exact-slim | 3.62 | 21.6 | 0.00 | 0 | 0/40 |
| equal-none-small-exact | exact-sign | 3.72 | 21.9 | 0.00 | 0 | 0/40 |
| equal-none-small-exact | exact-dense | 3.58 | 21.5 | 0.00 | 0 | 0/40 |
| equal-none-small-exact | v47 | 3.62 | 21.9 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | DuckDB | 4.27 | 20.0 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | exact-slim | 3.88 | 21.9 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | exact-sign | 3.85 | 22.1 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | exact-dense | 3.91 | 21.8 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | v47 | 3.84 | 21.5 | 0.00 | 0 | 0/40 |
| equal-none-medium-exact | DuckDB | 5.75 | 28.0 | 0.00 | 0 | 0/40 |
| equal-none-medium-exact | exact-slim | 4.78 | 26.1 | 0.00 | 0 | 0/40 |
| equal-none-medium-exact | exact-sign | 4.63 | 25.5 | 0.00 | 0 | 0/40 |
| equal-none-medium-exact | exact-dense | 4.63 | 26.2 | 0.00 | 0 | 0/40 |
| equal-none-medium-exact | v47 | 4.83 | 26.3 | 0.00 | 0 | 0/40 |
| equal-none-longer-exact | DuckDB | 10.24 | 57.5 | 0.00 | 0 | 0/40 |
| equal-none-longer-exact | exact-slim | 7.08 | 39.7 | 0.00 | 0 | 0/40 |
| equal-none-longer-exact | exact-sign | 7.06 | 39.3 | 0.00 | 0 | 0/40 |
| equal-none-longer-exact | exact-dense | 6.96 | 39.4 | 0.00 | 0 | 0/40 |
| equal-none-longer-exact | v47 | 7.05 | 39.4 | 0.00 | 0 | 0/40 |
| equal-snappy-small-exact | DuckDB | 4.37 | 18.7 | 0.00 | 0 | 0/40 |
| equal-snappy-small-exact | exact-slim | 4.08 | 23.0 | 0.00 | 0 | 0/40 |
| equal-snappy-small-exact | exact-sign | 4.00 | 23.1 | 0.00 | 0 | 0/40 |
| equal-snappy-small-exact | exact-dense | 4.08 | 23.5 | 0.00 | 0 | 0/40 |
| equal-snappy-small-exact | v47 | 3.99 | 23.4 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-exact | DuckDB | 5.94 | 29.6 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-exact | exact-slim | 5.04 | 28.3 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-exact | exact-sign | 4.93 | 27.5 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-exact | exact-dense | 4.92 | 27.5 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-exact | v47 | 4.94 | 28.6 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | DuckDB | 10.78 | 58.7 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | exact-slim | 7.38 | 42.7 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | exact-sign | 7.48 | 42.8 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | exact-dense | 7.32 | 42.7 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | v47 | 7.34 | 42.3 | 0.00 | 0 | 0/40 |
| large-4-exact | DuckDB | 40.02 | 275.1 | 0.00 | 0 | 0/40 |
| large-4-exact | exact-slim | 51.44 | 337.5 | 0.00 | 0 | 0/40 |
| large-4-exact | exact-sign | 51.31 | 335.0 | 0.00 | 0 | 0/40 |
| large-4-exact | exact-dense | 45.54 | 312.2 | 0.00 | 0 | 0/40 |
| large-4-exact | v47 | 51.53 | 337.9 | 0.00 | 0 | 0/40 |
| large-12-exact | DuckDB | 124.97 | 956.0 | 0.00 | 0 | 0/40 |
| large-12-exact | exact-slim | 228.15 | 1614.1 | 0.00 | 0 | 0/40 |
| large-12-exact | exact-sign | 228.62 | 1626.8 | 0.00 | 0 | 0/40 |
| large-12-exact | exact-dense | 213.14 | 1545.6 | 0.00 | 0 | 0/40 |
| large-12-exact | v47 | 229.98 | 1643.0 | 0.00 | 0 | 0/40 |
| large-17-exact | DuckDB | 207.19 | 1591.0 | 0.00 | 0 | 0/40 |
| large-17-exact | exact-slim | 358.23 | 2624.9 | 0.00 | 0 | 0/40 |
| large-17-exact | exact-sign | 373.30 | 2695.4 | 0.00 | 0 | 0/40 |
| large-17-exact | exact-dense | 325.09 | 2438.1 | 0.00 | 0 | 0/40 |
| large-17-exact | v47 | 376.56 | 2719.8 | 0.00 | 0 | 0/40 |

[marker48-a](marker48-a-stats.csv) · [marker48-b](marker48-b-stats.csv)
