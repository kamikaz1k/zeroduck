### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 60.06 | 234.5 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | exact-sign | 28.37 | 130.9 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | publish-sign | 28.07 | 130.6 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | publish-dense | 27.56 | 127.5 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | v47 | 27.42 | 124.0 | 0.00 | 0 | 0/40 |
| Q5 distinct users | DuckDB | 319.31 | 2463.3 | 0.00 | 0 | 0/40 |
| Q5 distinct users | exact-sign | 106.05 | 729.9 | 0.00 | 0 | 0/40 |
| Q5 distinct users | publish-sign | 104.99 | 719.2 | 0.00 | 0 | 0/40 |
| Q5 distinct users | publish-dense | 106.61 | 723.7 | 0.00 | 0 | 0/40 |
| Q5 distinct users | v47 | 106.51 | 721.7 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | DuckDB | 431.27 | 3305.1 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | exact-sign | 273.11 | 2005.3 | 0.00 | 0 | 1/40 |
| Q6 distinct phrases | publish-sign | 259.32 | 1888.3 | 0.00 | 0 | 1/40 |
| Q6 distinct phrases | publish-dense | 269.90 | 1938.4 | 0.00 | 0 | 1/40 |
| Q6 distinct phrases | v47 | 284.06 | 2064.2 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | DuckDB | 490.85 | 3785.4 | 0.00 | 0 | 1/40 |
| Q13 phrase ranking | exact-sign | 291.95 | 2096.9 | 0.00 | 0 | 2/40 |
| Q13 phrase ranking | publish-sign | 294.00 | 2136.2 | 0.00 | 0 | 4/40 |
| Q13 phrase ranking | publish-dense | 283.44 | 2057.7 | 0.00 | 0 | 4/40 |
| Q13 phrase ranking | v47 | 302.11 | 2182.1 | 0.00 | 0 | 3/40 |
| report-Q15-100 | DuckDB | 628.52 | 4859.0 | 0.00 | 0 | 0/40 |
| report-Q15-100 | exact-sign | 402.31 | 2941.2 | 0.00 | 0 | 4/40 |
| report-Q15-100 | publish-sign | 394.53 | 2895.2 | 0.00 | 0 | 1/40 |
| report-Q15-100 | publish-dense | 393.26 | 2853.7 | 0.00 | 0 | 3/40 |
| report-Q15-100 | v47 | 403.87 | 2970.7 | 0.00 | 0 | 1/40 |
| phrases8 | DuckDB | 37.33 | 233.5 | 0.00 | 0 | 0/40 |
| phrases8 | exact-sign | 27.87 | 146.1 | 0.00 | 0 | 0/40 |
| phrases8 | publish-sign | 27.77 | 147.2 | 0.00 | 0 | 0/40 |
| phrases8 | publish-dense | 27.66 | 148.0 | 0.00 | 0 | 0/40 |
| phrases8 | v47 | 29.04 | 151.9 | 0.00 | 0 | 0/40 |
| top8 | DuckDB | 42.51 | 268.3 | 0.00 | 0 | 0/40 |
| top8 | exact-sign | 33.14 | 163.1 | 0.00 | 0 | 0/40 |
| top8 | publish-sign | 33.58 | 163.2 | 0.00 | 0 | 0/40 |
| top8 | publish-dense | 33.28 | 162.8 | 0.00 | 0 | 0/40 |
| top8 | v47 | 33.45 | 158.9 | 0.00 | 0 | 0/40 |
| exact-Title-8 | DuckDB | 170.38 | 1161.7 | 0.00 | 0 | 0/40 |
| exact-Title-8 | exact-sign | 116.28 | 728.5 | 0.00 | 0 | 0/40 |
| exact-Title-8 | publish-sign | 119.84 | 725.9 | 0.00 | 0 | 0/40 |
| exact-Title-8 | publish-dense | 119.27 | 724.5 | 0.00 | 0 | 0/40 |
| exact-Title-8 | v47 | 123.27 | 746.8 | 0.00 | 0 | 0/40 |
| exact-URL-8 | DuckDB | 154.21 | 1043.4 | 0.00 | 0 | 0/40 |
| exact-URL-8 | exact-sign | 109.45 | 651.3 | 0.00 | 0 | 0/40 |
| exact-URL-8 | publish-sign | 108.10 | 666.3 | 0.00 | 0 | 0/40 |
| exact-URL-8 | publish-dense | 108.82 | 661.1 | 0.00 | 0 | 0/40 |
| exact-URL-8 | v47 | 117.10 | 697.9 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | DuckDB | 156.49 | 1098.0 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | exact-sign | 116.53 | 690.7 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | publish-sign | 112.97 | 671.7 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | publish-dense | 117.47 | 689.5 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | v47 | 116.24 | 692.2 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | DuckDB | 5.75 | 25.6 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | exact-sign | 1.40 | 5.6 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | publish-sign | 1.39 | 5.6 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | publish-dense | 1.41 | 5.7 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | v47 | 1.31 | 5.5 | 0.00 | 0 | 0/40 |
| self-hot-exact | DuckDB | 18.41 | 120.0 | 0.00 | 0 | 0/40 |
| self-hot-exact | exact-sign | 8.92 | 55.5 | 0.00 | 0 | 0/40 |
| self-hot-exact | publish-sign | 8.77 | 56.2 | 0.00 | 0 | 0/40 |
| self-hot-exact | publish-dense | 8.69 | 55.0 | 0.00 | 0 | 0/40 |
| self-hot-exact | v47 | 8.73 | 55.8 | 0.00 | 0 | 0/40 |
| self-many-exact | DuckDB | 42.22 | 291.3 | 0.00 | 0 | 0/40 |
| self-many-exact | exact-sign | 31.04 | 214.1 | 0.00 | 0 | 0/40 |
| self-many-exact | publish-sign | 30.08 | 200.0 | 0.00 | 0 | 0/40 |
| self-many-exact | publish-dense | 28.81 | 199.8 | 0.00 | 0 | 0/40 |
| self-many-exact | v47 | 32.06 | 224.8 | 0.00 | 0 | 0/40 |
| self-dict-exact | DuckDB | 4.88 | 25.3 | 0.00 | 0 | 0/40 |
| self-dict-exact | exact-sign | 2.21 | 12.5 | 0.00 | 0 | 0/40 |
| self-dict-exact | publish-sign | 2.17 | 12.3 | 0.00 | 0 | 0/40 |
| self-dict-exact | publish-dense | 2.20 | 12.3 | 0.00 | 0 | 0/40 |
| self-dict-exact | v47 | 2.19 | 12.4 | 0.00 | 0 | 0/40 |
| self-spread-exact | DuckDB | 19.38 | 120.8 | 0.00 | 0 | 0/40 |
| self-spread-exact | exact-sign | 9.13 | 57.5 | 0.00 | 0 | 0/40 |
| self-spread-exact | publish-sign | 9.15 | 57.7 | 0.00 | 0 | 0/40 |
| self-spread-exact | publish-dense | 8.80 | 56.1 | 0.00 | 0 | 0/40 |
| self-spread-exact | v47 | 8.77 | 56.9 | 0.00 | 0 | 0/40 |
| short-variable-exact | DuckDB | 4.82 | 19.7 | 0.00 | 0 | 0/40 |
| short-variable-exact | exact-sign | 4.44 | 22.7 | 0.00 | 0 | 0/40 |
| short-variable-exact | publish-sign | 4.26 | 23.3 | 0.00 | 0 | 0/40 |
| short-variable-exact | publish-dense | 4.15 | 22.4 | 0.00 | 0 | 0/40 |
| short-variable-exact | v47 | 4.14 | 22.9 | 0.00 | 0 | 0/40 |
| short-be2-exact | DuckDB | 3.55 | 14.3 | 0.00 | 0 | 0/40 |
| short-be2-exact | exact-sign | 1.49 | 7.2 | 0.00 | 0 | 0/40 |
| short-be2-exact | publish-sign | 1.53 | 7.3 | 0.00 | 0 | 0/40 |
| short-be2-exact | publish-dense | 1.47 | 7.3 | 0.00 | 0 | 0/40 |
| short-be2-exact | v47 | 1.53 | 7.3 | 0.00 | 0 | 0/40 |
| short-le3-exact | DuckDB | 3.82 | 15.4 | 0.00 | 0 | 0/40 |
| short-le3-exact | exact-sign | 1.81 | 8.2 | 0.00 | 0 | 0/40 |
| short-le3-exact | publish-sign | 1.71 | 7.8 | 0.00 | 0 | 0/40 |
| short-le3-exact | publish-dense | 1.72 | 8.1 | 0.00 | 0 | 0/40 |
| short-le3-exact | v47 | 1.70 | 7.9 | 0.00 | 0 | 0/40 |
| short-be16-exact | DuckDB | 4.83 | 19.1 | 0.00 | 0 | 0/40 |
| short-be16-exact | exact-sign | 5.29 | 30.5 | 0.00 | 0 | 0/40 |
| short-be16-exact | publish-sign | 5.70 | 31.9 | 0.00 | 0 | 0/40 |
| short-be16-exact | publish-dense | 5.25 | 30.1 | 0.00 | 0 | 0/40 |
| short-be16-exact | v47 | 5.44 | 30.4 | 0.00 | 0 | 0/40 |
| short-digits-exact | DuckDB | 4.35 | 16.9 | 0.00 | 0 | 0/40 |
| short-digits-exact | exact-sign | 3.06 | 15.6 | 0.00 | 0 | 0/40 |
| short-digits-exact | publish-sign | 3.12 | 15.8 | 0.00 | 0 | 0/40 |
| short-digits-exact | publish-dense | 3.21 | 16.0 | 0.00 | 0 | 0/40 |
| short-digits-exact | v47 | 3.07 | 15.8 | 0.00 | 0 | 0/40 |
| short-collisions-exact | DuckDB | 3.37 | 12.1 | 0.00 | 0 | 0/40 |
| short-collisions-exact | exact-sign | 3.50 | 16.5 | 0.00 | 0 | 0/40 |
| short-collisions-exact | publish-sign | 3.35 | 16.4 | 0.00 | 0 | 0/40 |
| short-collisions-exact | publish-dense | 2.76 | 16.0 | 0.00 | 0 | 0/40 |
| short-collisions-exact | v47 | 3.30 | 16.3 | 0.00 | 0 | 0/40 |
| equal-none-small-exact | DuckDB | 4.23 | 18.1 | 0.00 | 0 | 0/40 |
| equal-none-small-exact | exact-sign | 3.81 | 21.3 | 0.00 | 0 | 0/40 |
| equal-none-small-exact | publish-sign | 3.84 | 21.6 | 0.00 | 0 | 0/40 |
| equal-none-small-exact | publish-dense | 3.80 | 21.9 | 0.00 | 0 | 0/40 |
| equal-none-small-exact | v47 | 3.78 | 21.6 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | DuckDB | 4.74 | 21.0 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | exact-sign | 4.08 | 22.3 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | publish-sign | 4.19 | 22.7 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | publish-dense | 4.20 | 22.6 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | v47 | 4.25 | 22.7 | 0.00 | 0 | 0/40 |
| equal-none-medium-exact | DuckDB | 6.24 | 29.7 | 0.00 | 0 | 0/40 |
| equal-none-medium-exact | exact-sign | 4.88 | 26.5 | 0.00 | 0 | 0/40 |
| equal-none-medium-exact | publish-sign | 5.12 | 27.1 | 0.00 | 0 | 0/40 |
| equal-none-medium-exact | publish-dense | 4.72 | 26.4 | 0.00 | 0 | 0/40 |
| equal-none-medium-exact | v47 | 5.00 | 26.9 | 0.00 | 0 | 0/40 |
| equal-none-longer-exact | DuckDB | 10.49 | 56.2 | 0.00 | 0 | 0/40 |
| equal-none-longer-exact | exact-sign | 7.04 | 39.0 | 0.00 | 0 | 0/40 |
| equal-none-longer-exact | publish-sign | 7.10 | 39.6 | 0.00 | 0 | 0/40 |
| equal-none-longer-exact | publish-dense | 7.10 | 39.5 | 0.00 | 0 | 0/40 |
| equal-none-longer-exact | v47 | 7.07 | 39.4 | 0.00 | 0 | 0/40 |
| equal-snappy-small-exact | DuckDB | 4.05 | 18.1 | 0.00 | 0 | 0/40 |
| equal-snappy-small-exact | exact-sign | 3.81 | 23.2 | 0.00 | 0 | 0/40 |
| equal-snappy-small-exact | publish-sign | 3.80 | 22.0 | 0.00 | 0 | 0/40 |
| equal-snappy-small-exact | publish-dense | 3.78 | 21.6 | 0.00 | 0 | 0/40 |
| equal-snappy-small-exact | v47 | 3.82 | 22.8 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-exact | DuckDB | 5.63 | 27.2 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-exact | exact-sign | 4.77 | 27.3 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-exact | publish-sign | 4.60 | 26.3 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-exact | publish-dense | 4.66 | 27.2 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-exact | v47 | 4.50 | 26.9 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | DuckDB | 10.43 | 57.4 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | exact-sign | 7.34 | 42.6 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | publish-sign | 7.22 | 41.8 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | publish-dense | 7.49 | 43.3 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | v47 | 7.34 | 42.2 | 0.00 | 0 | 0/40 |
| large-4-exact | DuckDB | 40.43 | 285.7 | 0.00 | 0 | 0/40 |
| large-4-exact | exact-sign | 54.29 | 341.4 | 0.00 | 0 | 0/40 |
| large-4-exact | publish-sign | 55.94 | 357.0 | 0.00 | 0 | 0/40 |
| large-4-exact | publish-dense | 47.86 | 319.1 | 0.00 | 0 | 0/40 |
| large-4-exact | v47 | 53.22 | 351.9 | 0.00 | 0 | 0/40 |
| large-12-exact | DuckDB | 120.78 | 905.7 | 0.00 | 0 | 0/40 |
| large-12-exact | exact-sign | 226.16 | 1586.7 | 0.00 | 0 | 0/40 |
| large-12-exact | publish-sign | 222.08 | 1575.5 | 0.00 | 0 | 0/40 |
| large-12-exact | publish-dense | 201.86 | 1464.8 | 0.00 | 0 | 0/40 |
| large-12-exact | v47 | 227.56 | 1609.7 | 0.00 | 0 | 0/40 |
| large-17-exact | DuckDB | 191.09 | 1472.4 | 0.00 | 0 | 0/40 |
| large-17-exact | exact-sign | 369.68 | 2687.4 | 0.00 | 0 | 0/40 |
| large-17-exact | publish-sign | 361.74 | 2632.4 | 0.00 | 0 | 0/40 |
| large-17-exact | publish-dense | 327.18 | 2427.0 | 0.00 | 0 | 0/40 |
| large-17-exact | v47 | 366.59 | 2661.4 | 0.00 | 0 | 0/40 |

[presence48-a](presence48-a-stats.csv) · [presence48-b](presence48-b-stats.csv)
