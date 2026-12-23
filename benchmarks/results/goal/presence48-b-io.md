### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 59.97 | 234.5 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | publish-dense | 27.57 | 129.4 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | publish-sign | 27.71 | 129.5 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | exact-sign | 27.86 | 128.5 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v47 | 27.01 | 122.8 | 0.00 | 0 | 0/20 |
| Q5 distinct users | DuckDB | 322.78 | 2496.4 | 0.00 | 0 | 0/20 |
| Q5 distinct users | publish-dense | 106.84 | 726.1 | 0.00 | 0 | 0/20 |
| Q5 distinct users | publish-sign | 105.35 | 718.2 | 0.00 | 0 | 0/20 |
| Q5 distinct users | exact-sign | 105.89 | 729.9 | 0.00 | 0 | 0/20 |
| Q5 distinct users | v47 | 109.44 | 733.5 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 442.52 | 3392.2 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | publish-dense | 283.72 | 2061.4 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | publish-sign | 261.16 | 1896.9 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | exact-sign | 271.59 | 1982.5 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v47 | 285.52 | 2103.3 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | DuckDB | 509.60 | 3911.4 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | publish-dense | 298.89 | 2189.5 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | publish-sign | 295.07 | 2125.8 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | exact-sign | 314.00 | 2293.6 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | v47 | 326.55 | 2405.8 | 0.00 | 0 | 0/20 |
| large-17-exact | DuckDB | 191.08 | 1475.5 | 0.00 | 0 | 0/20 |
| large-17-exact | publish-dense | 327.18 | 2427.0 | 0.00 | 0 | 0/20 |
| large-17-exact | publish-sign | 372.01 | 2714.8 | 0.00 | 0 | 0/20 |
| large-17-exact | exact-sign | 373.75 | 2724.0 | 0.00 | 0 | 0/20 |
| large-17-exact | v47 | 376.08 | 2721.2 | 0.00 | 0 | 0/20 |
| large-12-exact | DuckDB | 115.87 | 872.9 | 0.00 | 0 | 0/20 |
| large-12-exact | publish-dense | 198.28 | 1450.9 | 0.00 | 0 | 0/20 |
| large-12-exact | publish-sign | 219.75 | 1547.5 | 0.00 | 0 | 0/20 |
| large-12-exact | exact-sign | 239.00 | 1676.0 | 0.00 | 0 | 0/20 |
| large-12-exact | v47 | 225.31 | 1609.7 | 0.00 | 0 | 0/20 |
| large-4-exact | DuckDB | 38.80 | 273.3 | 0.00 | 0 | 0/20 |
| large-4-exact | publish-dense | 45.06 | 307.2 | 0.00 | 0 | 0/20 |
| large-4-exact | publish-sign | 52.65 | 340.5 | 0.00 | 0 | 0/20 |
| large-4-exact | exact-sign | 51.28 | 334.6 | 0.00 | 0 | 0/20 |
| large-4-exact | v47 | 51.45 | 342.1 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | DuckDB | 11.12 | 57.8 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | publish-dense | 7.63 | 43.4 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | publish-sign | 7.35 | 41.5 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | exact-sign | 7.48 | 42.8 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | v47 | 7.42 | 42.8 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | DuckDB | 5.51 | 25.9 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | publish-dense | 4.67 | 27.2 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | publish-sign | 4.68 | 27.2 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | exact-sign | 4.80 | 27.4 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | v47 | 4.47 | 27.1 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | DuckDB | 4.18 | 18.2 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | publish-dense | 4.07 | 23.3 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | publish-sign | 3.91 | 22.7 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | exact-sign | 3.96 | 23.3 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | v47 | 3.97 | 22.4 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | DuckDB | 10.38 | 54.3 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | publish-dense | 7.13 | 39.1 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | publish-sign | 7.02 | 39.3 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | exact-sign | 7.10 | 39.0 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | v47 | 7.16 | 39.0 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | DuckDB | 5.64 | 27.2 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | publish-dense | 4.47 | 25.8 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | publish-sign | 4.70 | 25.5 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | exact-sign | 4.53 | 25.9 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | v47 | 4.61 | 24.7 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | DuckDB | 4.58 | 20.7 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | publish-dense | 4.26 | 22.6 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | publish-sign | 4.08 | 22.2 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | exact-sign | 4.03 | 21.7 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | v47 | 4.09 | 22.4 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | DuckDB | 4.33 | 17.4 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | publish-dense | 3.84 | 21.7 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | publish-sign | 3.71 | 20.6 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | exact-sign | 3.78 | 20.6 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | v47 | 3.67 | 21.1 | 0.00 | 0 | 0/20 |
| short-collisions-exact | DuckDB | 3.20 | 11.3 | 0.00 | 0 | 0/20 |
| short-collisions-exact | publish-dense | 2.73 | 15.8 | 0.00 | 0 | 0/20 |
| short-collisions-exact | publish-sign | 2.98 | 16.0 | 0.00 | 0 | 0/20 |
| short-collisions-exact | exact-sign | 3.09 | 15.7 | 0.00 | 0 | 0/20 |
| short-collisions-exact | v47 | 2.92 | 15.8 | 0.00 | 0 | 0/20 |
| short-digits-exact | DuckDB | 4.30 | 16.2 | 0.00 | 0 | 0/20 |
| short-digits-exact | publish-dense | 3.25 | 15.2 | 0.00 | 0 | 0/20 |
| short-digits-exact | publish-sign | 3.12 | 15.4 | 0.00 | 0 | 0/20 |
| short-digits-exact | exact-sign | 2.92 | 15.3 | 0.00 | 0 | 0/20 |
| short-digits-exact | v47 | 3.00 | 15.6 | 0.00 | 0 | 0/20 |
| short-be16-exact | DuckDB | 4.05 | 16.5 | 0.00 | 0 | 0/20 |
| short-be16-exact | publish-dense | 4.87 | 29.4 | 0.00 | 0 | 0/20 |
| short-be16-exact | publish-sign | 4.70 | 27.0 | 0.00 | 0 | 0/20 |
| short-be16-exact | exact-sign | 4.78 | 27.8 | 0.00 | 0 | 0/20 |
| short-be16-exact | v47 | 4.92 | 27.2 | 0.00 | 0 | 0/20 |
| short-le3-exact | DuckDB | 3.63 | 14.5 | 0.00 | 0 | 0/20 |
| short-le3-exact | publish-dense | 1.60 | 7.9 | 0.00 | 0 | 0/20 |
| short-le3-exact | publish-sign | 1.54 | 7.7 | 0.00 | 0 | 0/20 |
| short-le3-exact | exact-sign | 1.59 | 7.5 | 0.00 | 0 | 0/20 |
| short-le3-exact | v47 | 1.60 | 7.8 | 0.00 | 0 | 0/20 |
| short-be2-exact | DuckDB | 3.47 | 14.2 | 0.00 | 0 | 0/20 |
| short-be2-exact | publish-dense | 1.50 | 7.3 | 0.00 | 0 | 0/20 |
| short-be2-exact | publish-sign | 1.51 | 7.2 | 0.00 | 0 | 0/20 |
| short-be2-exact | exact-sign | 1.46 | 7.1 | 0.00 | 0 | 0/20 |
| short-be2-exact | v47 | 1.57 | 7.2 | 0.00 | 0 | 0/20 |
| short-variable-exact | DuckDB | 4.46 | 18.3 | 0.00 | 0 | 0/20 |
| short-variable-exact | publish-dense | 3.80 | 22.6 | 0.00 | 0 | 0/20 |
| short-variable-exact | publish-sign | 3.86 | 23.2 | 0.00 | 0 | 0/20 |
| short-variable-exact | exact-sign | 3.92 | 22.3 | 0.00 | 0 | 0/20 |
| short-variable-exact | v47 | 3.88 | 22.7 | 0.00 | 0 | 0/20 |
| self-spread-exact | DuckDB | 18.85 | 115.5 | 0.00 | 0 | 0/20 |
| self-spread-exact | publish-dense | 8.70 | 55.0 | 0.00 | 0 | 0/20 |
| self-spread-exact | publish-sign | 8.77 | 55.1 | 0.00 | 0 | 0/20 |
| self-spread-exact | exact-sign | 8.78 | 55.3 | 0.00 | 0 | 0/20 |
| self-spread-exact | v47 | 8.67 | 55.0 | 0.00 | 0 | 0/20 |
| self-dict-exact | DuckDB | 4.73 | 24.9 | 0.00 | 0 | 0/20 |
| self-dict-exact | publish-dense | 2.16 | 12.2 | 0.00 | 0 | 0/20 |
| self-dict-exact | publish-sign | 2.15 | 12.2 | 0.00 | 0 | 0/20 |
| self-dict-exact | exact-sign | 2.19 | 12.4 | 0.00 | 0 | 0/20 |
| self-dict-exact | v47 | 2.16 | 12.3 | 0.00 | 0 | 0/20 |
| self-many-exact | DuckDB | 40.26 | 279.6 | 0.00 | 0 | 0/20 |
| self-many-exact | publish-dense | 26.82 | 185.5 | 0.00 | 0 | 0/20 |
| self-many-exact | publish-sign | 29.87 | 195.6 | 0.00 | 0 | 0/20 |
| self-many-exact | exact-sign | 30.83 | 209.6 | 0.00 | 0 | 0/20 |
| self-many-exact | v47 | 31.34 | 214.0 | 0.00 | 0 | 0/20 |
| self-hot-exact | DuckDB | 18.31 | 116.7 | 0.00 | 0 | 0/20 |
| self-hot-exact | publish-dense | 8.65 | 55.0 | 0.00 | 0 | 0/20 |
| self-hot-exact | publish-sign | 8.84 | 56.2 | 0.00 | 0 | 0/20 |
| self-hot-exact | exact-sign | 8.99 | 55.7 | 0.00 | 0 | 0/20 |
| self-hot-exact | v47 | 8.73 | 55.8 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | DuckDB | 5.47 | 24.1 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | publish-dense | 1.25 | 5.4 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | publish-sign | 1.30 | 5.4 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | exact-sign | 1.32 | 5.4 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | v47 | 1.26 | 5.3 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | DuckDB | 148.37 | 1022.5 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | publish-dense | 108.68 | 639.0 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | publish-sign | 109.34 | 652.7 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | exact-sign | 113.75 | 645.0 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | v47 | 113.70 | 664.3 | 0.00 | 0 | 0/20 |
| exact-URL-8 | DuckDB | 152.52 | 1043.4 | 0.00 | 0 | 0/20 |
| exact-URL-8 | publish-dense | 112.33 | 674.3 | 0.00 | 0 | 0/20 |
| exact-URL-8 | publish-sign | 107.54 | 646.9 | 0.00 | 0 | 0/20 |
| exact-URL-8 | exact-sign | 114.17 | 677.3 | 0.00 | 0 | 0/20 |
| exact-URL-8 | v47 | 111.80 | 670.2 | 0.00 | 0 | 0/20 |
| exact-Title-8 | DuckDB | 177.71 | 1206.2 | 0.00 | 0 | 0/20 |
| exact-Title-8 | publish-dense | 118.76 | 724.5 | 0.00 | 0 | 0/20 |
| exact-Title-8 | publish-sign | 130.94 | 780.3 | 0.00 | 0 | 0/20 |
| exact-Title-8 | exact-sign | 124.81 | 758.2 | 0.00 | 0 | 0/20 |
| exact-Title-8 | v47 | 123.60 | 748.5 | 0.00 | 0 | 0/20 |
| top8 | DuckDB | 41.66 | 265.6 | 0.00 | 0 | 0/20 |
| top8 | publish-dense | 33.65 | 162.8 | 0.00 | 0 | 0/20 |
| top8 | publish-sign | 33.41 | 159.6 | 0.00 | 0 | 0/20 |
| top8 | exact-sign | 33.19 | 164.4 | 0.00 | 0 | 0/20 |
| top8 | v47 | 33.34 | 158.1 | 0.00 | 0 | 0/20 |
| phrases8 | DuckDB | 37.13 | 233.0 | 0.00 | 0 | 0/20 |
| phrases8 | publish-dense | 27.59 | 147.5 | 0.00 | 0 | 0/20 |
| phrases8 | publish-sign | 27.77 | 145.5 | 0.00 | 0 | 0/20 |
| phrases8 | exact-sign | 27.52 | 145.9 | 0.00 | 0 | 0/20 |
| phrases8 | v47 | 28.66 | 150.8 | 0.00 | 0 | 0/20 |
| report-Q15-100 | DuckDB | 634.13 | 4890.7 | 0.00 | 0 | 0/20 |
| report-Q15-100 | publish-dense | 430.94 | 3177.9 | 0.00 | 0 | 1/20 |
| report-Q15-100 | publish-sign | 400.58 | 2944.7 | 0.00 | 0 | 0/20 |
| report-Q15-100 | exact-sign | 408.75 | 2967.3 | 0.00 | 0 | 1/20 |
| report-Q15-100 | v47 | 423.79 | 3006.7 | 0.00 | 0 | 0/20 |

[presence48-b](presence48-b-stats.csv)
