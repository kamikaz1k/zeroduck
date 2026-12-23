### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 60.26 | 242.8 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | exact-sign | 28.49 | 131.3 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | publish-sign | 28.23 | 130.6 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | publish-dense | 27.48 | 127.0 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v47 | 27.95 | 128.9 | 0.00 | 0 | 0/20 |
| Q5 distinct users | DuckDB | 309.06 | 2399.6 | 0.00 | 0 | 0/20 |
| Q5 distinct users | exact-sign | 107.34 | 723.9 | 0.00 | 0 | 0/20 |
| Q5 distinct users | publish-sign | 104.94 | 722.2 | 0.00 | 0 | 0/20 |
| Q5 distinct users | publish-dense | 105.03 | 721.0 | 0.00 | 0 | 0/20 |
| Q5 distinct users | v47 | 104.48 | 708.1 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 427.10 | 3282.8 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | exact-sign | 274.88 | 2026.3 | 0.00 | 0 | 1/20 |
| Q6 distinct phrases | publish-sign | 257.79 | 1869.9 | 0.00 | 0 | 1/20 |
| Q6 distinct phrases | publish-dense | 251.62 | 1838.8 | 0.00 | 0 | 1/20 |
| Q6 distinct phrases | v47 | 277.39 | 2001.1 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | DuckDB | 456.35 | 3538.3 | 0.00 | 0 | 1/20 |
| Q13 phrase ranking | exact-sign | 271.64 | 1947.0 | 0.00 | 0 | 2/20 |
| Q13 phrase ranking | publish-sign | 293.06 | 2154.1 | 0.00 | 0 | 4/20 |
| Q13 phrase ranking | publish-dense | 271.59 | 1929.5 | 0.00 | 0 | 4/20 |
| Q13 phrase ranking | v47 | 275.98 | 1948.2 | 0.00 | 0 | 3/20 |
| report-Q15-100 | DuckDB | 618.30 | 4750.9 | 0.00 | 0 | 0/20 |
| report-Q15-100 | exact-sign | 392.76 | 2900.3 | 0.00 | 0 | 3/20 |
| report-Q15-100 | publish-sign | 375.11 | 2711.2 | 0.00 | 0 | 1/20 |
| report-Q15-100 | publish-dense | 373.21 | 2740.9 | 0.00 | 0 | 2/20 |
| report-Q15-100 | v47 | 384.46 | 2852.5 | 0.00 | 0 | 1/20 |
| phrases8 | DuckDB | 37.86 | 238.1 | 0.00 | 0 | 0/20 |
| phrases8 | exact-sign | 28.01 | 147.2 | 0.00 | 0 | 0/20 |
| phrases8 | publish-sign | 27.86 | 149.3 | 0.00 | 0 | 0/20 |
| phrases8 | publish-dense | 27.98 | 150.3 | 0.00 | 0 | 0/20 |
| phrases8 | v47 | 29.16 | 159.4 | 0.00 | 0 | 0/20 |
| top8 | DuckDB | 43.21 | 273.7 | 0.00 | 0 | 0/20 |
| top8 | exact-sign | 33.02 | 160.7 | 0.00 | 0 | 0/20 |
| top8 | publish-sign | 33.58 | 168.5 | 0.00 | 0 | 0/20 |
| top8 | publish-dense | 33.22 | 162.9 | 0.00 | 0 | 0/20 |
| top8 | v47 | 33.68 | 162.7 | 0.00 | 0 | 0/20 |
| exact-Title-8 | DuckDB | 168.33 | 1145.6 | 0.00 | 0 | 0/20 |
| exact-Title-8 | exact-sign | 114.79 | 713.4 | 0.00 | 0 | 0/20 |
| exact-Title-8 | publish-sign | 116.01 | 711.2 | 0.00 | 0 | 0/20 |
| exact-Title-8 | publish-dense | 119.53 | 725.0 | 0.00 | 0 | 0/20 |
| exact-Title-8 | v47 | 122.80 | 743.2 | 0.00 | 0 | 0/20 |
| exact-URL-8 | DuckDB | 156.62 | 1045.3 | 0.00 | 0 | 0/20 |
| exact-URL-8 | exact-sign | 106.80 | 628.8 | 0.00 | 0 | 0/20 |
| exact-URL-8 | publish-sign | 112.34 | 682.3 | 0.00 | 0 | 0/20 |
| exact-URL-8 | publish-dense | 108.22 | 645.3 | 0.00 | 0 | 0/20 |
| exact-URL-8 | v47 | 119.28 | 721.0 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | DuckDB | 169.97 | 1183.5 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | exact-sign | 123.93 | 749.0 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | publish-sign | 114.36 | 685.1 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | publish-dense | 121.13 | 729.5 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | v47 | 132.77 | 793.5 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | DuckDB | 6.35 | 28.4 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | exact-sign | 1.58 | 5.9 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | publish-sign | 1.62 | 6.3 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | publish-dense | 1.59 | 6.1 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | v47 | 1.52 | 6.0 | 0.00 | 0 | 0/20 |
| self-hot-exact | DuckDB | 18.64 | 121.7 | 0.00 | 0 | 0/20 |
| self-hot-exact | exact-sign | 8.89 | 55.2 | 0.00 | 0 | 0/20 |
| self-hot-exact | publish-sign | 8.73 | 56.0 | 0.00 | 0 | 0/20 |
| self-hot-exact | publish-dense | 8.73 | 55.0 | 0.00 | 0 | 0/20 |
| self-hot-exact | v47 | 8.73 | 55.7 | 0.00 | 0 | 0/20 |
| self-many-exact | DuckDB | 43.02 | 296.4 | 0.00 | 0 | 0/20 |
| self-many-exact | exact-sign | 31.40 | 217.9 | 0.00 | 0 | 0/20 |
| self-many-exact | publish-sign | 32.04 | 213.3 | 0.00 | 0 | 0/20 |
| self-many-exact | publish-dense | 30.75 | 208.6 | 0.00 | 0 | 0/20 |
| self-many-exact | v47 | 35.81 | 244.3 | 0.00 | 0 | 0/20 |
| self-dict-exact | DuckDB | 5.05 | 25.6 | 0.00 | 0 | 0/20 |
| self-dict-exact | exact-sign | 2.26 | 12.5 | 0.00 | 0 | 0/20 |
| self-dict-exact | publish-sign | 2.19 | 12.5 | 0.00 | 0 | 0/20 |
| self-dict-exact | publish-dense | 2.28 | 12.4 | 0.00 | 0 | 0/20 |
| self-dict-exact | v47 | 2.25 | 12.6 | 0.00 | 0 | 0/20 |
| self-spread-exact | DuckDB | 22.63 | 151.4 | 0.00 | 0 | 0/20 |
| self-spread-exact | exact-sign | 9.60 | 59.8 | 0.00 | 0 | 0/20 |
| self-spread-exact | publish-sign | 10.57 | 66.8 | 0.00 | 0 | 0/20 |
| self-spread-exact | publish-dense | 9.77 | 64.9 | 0.00 | 0 | 0/20 |
| self-spread-exact | v47 | 10.27 | 62.1 | 0.00 | 0 | 0/20 |
| short-variable-exact | DuckDB | 5.30 | 20.6 | 0.00 | 0 | 0/20 |
| short-variable-exact | exact-sign | 4.88 | 24.6 | 0.00 | 0 | 0/20 |
| short-variable-exact | publish-sign | 4.84 | 23.8 | 0.00 | 0 | 0/20 |
| short-variable-exact | publish-dense | 4.55 | 21.6 | 0.00 | 0 | 0/20 |
| short-variable-exact | v47 | 4.80 | 23.2 | 0.00 | 0 | 0/20 |
| short-be2-exact | DuckDB | 3.67 | 14.5 | 0.00 | 0 | 0/20 |
| short-be2-exact | exact-sign | 1.52 | 7.3 | 0.00 | 0 | 0/20 |
| short-be2-exact | publish-sign | 1.53 | 7.3 | 0.00 | 0 | 0/20 |
| short-be2-exact | publish-dense | 1.45 | 7.1 | 0.00 | 0 | 0/20 |
| short-be2-exact | v47 | 1.49 | 7.3 | 0.00 | 0 | 0/20 |
| short-le3-exact | DuckDB | 4.30 | 16.3 | 0.00 | 0 | 0/20 |
| short-le3-exact | exact-sign | 1.92 | 8.8 | 0.00 | 0 | 0/20 |
| short-le3-exact | publish-sign | 1.98 | 8.5 | 0.00 | 0 | 0/20 |
| short-le3-exact | publish-dense | 1.94 | 8.5 | 0.00 | 0 | 0/20 |
| short-le3-exact | v47 | 1.96 | 7.9 | 0.00 | 0 | 0/20 |
| short-be16-exact | DuckDB | 5.85 | 23.6 | 0.00 | 0 | 0/20 |
| short-be16-exact | exact-sign | 6.62 | 39.0 | 0.00 | 0 | 0/20 |
| short-be16-exact | publish-sign | 8.50 | 50.5 | 0.00 | 0 | 0/20 |
| short-be16-exact | publish-dense | 6.90 | 36.6 | 0.00 | 0 | 0/20 |
| short-be16-exact | v47 | 7.48 | 40.1 | 0.00 | 0 | 0/20 |
| short-digits-exact | DuckDB | 4.60 | 18.4 | 0.00 | 0 | 0/20 |
| short-digits-exact | exact-sign | 3.12 | 16.3 | 0.00 | 0 | 0/20 |
| short-digits-exact | publish-sign | 3.16 | 16.4 | 0.00 | 0 | 0/20 |
| short-digits-exact | publish-dense | 3.00 | 16.6 | 0.00 | 0 | 0/20 |
| short-digits-exact | v47 | 3.13 | 16.5 | 0.00 | 0 | 0/20 |
| short-collisions-exact | DuckDB | 3.46 | 12.6 | 0.00 | 0 | 0/20 |
| short-collisions-exact | exact-sign | 3.57 | 17.1 | 0.00 | 0 | 0/20 |
| short-collisions-exact | publish-sign | 3.72 | 16.8 | 0.00 | 0 | 0/20 |
| short-collisions-exact | publish-dense | 3.42 | 17.0 | 0.00 | 0 | 0/20 |
| short-collisions-exact | v47 | 3.51 | 17.5 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | DuckDB | 4.04 | 18.2 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | exact-sign | 3.84 | 21.7 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | publish-sign | 4.11 | 22.7 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | publish-dense | 3.80 | 22.1 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | v47 | 4.01 | 22.4 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | DuckDB | 4.86 | 21.7 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | exact-sign | 4.26 | 22.6 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | publish-sign | 4.25 | 23.8 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | publish-dense | 4.17 | 22.3 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | v47 | 4.32 | 24.9 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | DuckDB | 7.11 | 32.7 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | exact-sign | 5.22 | 28.0 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | publish-sign | 5.62 | 31.4 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | publish-dense | 5.29 | 28.4 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | v47 | 5.68 | 28.9 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | DuckDB | 10.77 | 58.0 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | exact-sign | 6.98 | 39.1 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | publish-sign | 7.25 | 39.8 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | publish-dense | 7.10 | 39.6 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | v47 | 6.98 | 39.5 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | DuckDB | 3.95 | 18.1 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | exact-sign | 3.73 | 23.0 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | publish-sign | 3.68 | 21.8 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | publish-dense | 3.75 | 21.3 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | v47 | 3.75 | 22.8 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | DuckDB | 5.69 | 27.4 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | exact-sign | 4.69 | 27.0 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | publish-sign | 4.44 | 25.4 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | publish-dense | 4.65 | 27.1 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | v47 | 4.51 | 26.6 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | DuckDB | 10.27 | 57.2 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | exact-sign | 7.32 | 42.6 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | publish-sign | 7.17 | 41.8 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | publish-dense | 7.30 | 42.3 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | v47 | 7.28 | 41.7 | 0.00 | 0 | 0/20 |
| large-4-exact | DuckDB | 43.81 | 305.1 | 0.00 | 0 | 0/20 |
| large-4-exact | exact-sign | 57.47 | 362.5 | 0.00 | 0 | 0/20 |
| large-4-exact | publish-sign | 62.62 | 398.9 | 0.00 | 0 | 0/20 |
| large-4-exact | publish-dense | 51.35 | 345.3 | 0.00 | 0 | 0/20 |
| large-4-exact | v47 | 56.80 | 370.5 | 0.00 | 0 | 0/20 |
| large-12-exact | DuckDB | 127.11 | 934.7 | 0.00 | 0 | 0/20 |
| large-12-exact | exact-sign | 218.40 | 1517.8 | 0.00 | 0 | 0/20 |
| large-12-exact | publish-sign | 229.52 | 1637.6 | 0.00 | 0 | 0/20 |
| large-12-exact | publish-dense | 208.09 | 1525.7 | 0.00 | 0 | 0/20 |
| large-12-exact | v47 | 229.40 | 1608.5 | 0.00 | 0 | 0/20 |
| large-17-exact | DuckDB | 191.96 | 1461.8 | 0.00 | 0 | 0/20 |
| large-17-exact | exact-sign | 358.88 | 2628.5 | 0.00 | 0 | 0/20 |
| large-17-exact | publish-sign | 358.50 | 2619.0 | 0.00 | 0 | 0/20 |
| large-17-exact | publish-dense | 328.54 | 2469.8 | 0.00 | 0 | 0/20 |
| large-17-exact | v47 | 358.75 | 2603.2 | 0.00 | 0 | 0/20 |

[presence48-a](presence48-a-stats.csv)
