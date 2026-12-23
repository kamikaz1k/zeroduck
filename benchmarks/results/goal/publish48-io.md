### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 56.75 | 226.9 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | publish-first | 26.86 | 121.3 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | exact-dense | 27.26 | 125.4 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | publish-dense | 26.94 | 121.0 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | v47 | 26.86 | 122.8 | 0.00 | 0 | 0/40 |
| Q5 distinct users | DuckDB | 314.30 | 2417.5 | 0.00 | 0 | 0/40 |
| Q5 distinct users | publish-first | 102.22 | 698.8 | 0.00 | 0 | 0/40 |
| Q5 distinct users | exact-dense | 105.01 | 709.6 | 0.00 | 0 | 0/40 |
| Q5 distinct users | publish-dense | 102.70 | 704.9 | 0.00 | 0 | 0/40 |
| Q5 distinct users | v47 | 104.75 | 712.5 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | DuckDB | 420.46 | 3226.4 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | publish-first | 251.65 | 1824.4 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | exact-dense | 236.76 | 1732.3 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | publish-dense | 249.26 | 1814.6 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | v47 | 252.25 | 1824.3 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | DuckDB | 413.48 | 3165.9 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | publish-first | 259.08 | 1842.4 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | exact-dense | 256.83 | 1849.0 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | publish-dense | 264.22 | 1914.4 | 0.00 | 0 | 1/40 |
| Q13 phrase ranking | v47 | 268.75 | 1911.5 | 0.00 | 0 | 1/40 |
| report-Q15-100 | DuckDB | 618.00 | 4736.0 | 0.00 | 0 | 1/40 |
| report-Q15-100 | publish-first | 393.71 | 2896.7 | 0.00 | 0 | 0/40 |
| report-Q15-100 | exact-dense | 379.05 | 2768.6 | 0.00 | 0 | 1/40 |
| report-Q15-100 | publish-dense | 377.65 | 2795.4 | 0.00 | 0 | 0/40 |
| report-Q15-100 | v47 | 386.28 | 2800.0 | 0.00 | 0 | 1/40 |
| phrases8 | DuckDB | 38.47 | 243.2 | 0.00 | 0 | 0/40 |
| phrases8 | publish-first | 29.59 | 158.9 | 0.00 | 0 | 0/40 |
| phrases8 | exact-dense | 28.20 | 150.3 | 0.00 | 0 | 0/40 |
| phrases8 | publish-dense | 27.85 | 148.4 | 0.00 | 0 | 0/40 |
| phrases8 | v47 | 29.32 | 155.5 | 0.00 | 0 | 0/40 |
| top8 | DuckDB | 42.12 | 266.6 | 0.00 | 0 | 0/40 |
| top8 | publish-first | 33.40 | 160.4 | 0.00 | 0 | 0/40 |
| top8 | exact-dense | 33.71 | 163.6 | 0.00 | 0 | 0/40 |
| top8 | publish-dense | 34.10 | 164.1 | 0.00 | 0 | 0/40 |
| top8 | v47 | 33.37 | 164.9 | 0.00 | 0 | 0/40 |
| exact-Title-8 | DuckDB | 178.96 | 1221.6 | 0.00 | 0 | 0/40 |
| exact-Title-8 | publish-first | 128.09 | 788.1 | 0.00 | 0 | 0/40 |
| exact-Title-8 | exact-dense | 125.58 | 760.9 | 0.00 | 0 | 0/40 |
| exact-Title-8 | publish-dense | 128.87 | 802.5 | 0.00 | 0 | 0/40 |
| exact-Title-8 | v47 | 131.04 | 799.0 | 0.00 | 0 | 0/40 |
| exact-URL-8 | DuckDB | 152.83 | 1018.1 | 0.00 | 0 | 0/40 |
| exact-URL-8 | publish-first | 113.19 | 691.3 | 0.00 | 0 | 0/40 |
| exact-URL-8 | exact-dense | 111.03 | 657.8 | 0.00 | 0 | 0/40 |
| exact-URL-8 | publish-dense | 106.29 | 641.0 | 0.00 | 0 | 0/40 |
| exact-URL-8 | v47 | 108.10 | 658.6 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | DuckDB | 157.25 | 1067.2 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | publish-first | 120.29 | 707.0 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | exact-dense | 107.52 | 654.1 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | publish-dense | 109.34 | 654.8 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | v47 | 112.20 | 653.7 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | DuckDB | 5.65 | 24.9 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | publish-first | 1.39 | 5.5 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | exact-dense | 1.41 | 5.6 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | publish-dense | 1.33 | 5.5 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | v47 | 1.38 | 5.6 | 0.00 | 0 | 0/40 |
| self-hot-exact | DuckDB | 22.75 | 139.6 | 0.00 | 0 | 0/40 |
| self-hot-exact | publish-first | 11.32 | 70.9 | 0.00 | 0 | 0/40 |
| self-hot-exact | exact-dense | 10.37 | 64.6 | 0.00 | 0 | 0/40 |
| self-hot-exact | publish-dense | 11.64 | 72.2 | 0.00 | 0 | 0/40 |
| self-hot-exact | v47 | 9.78 | 61.4 | 0.00 | 0 | 0/40 |
| self-many-exact | DuckDB | 40.42 | 275.2 | 0.00 | 0 | 0/40 |
| self-many-exact | publish-first | 31.58 | 216.5 | 0.00 | 0 | 0/40 |
| self-many-exact | exact-dense | 28.36 | 194.5 | 0.00 | 0 | 0/40 |
| self-many-exact | publish-dense | 28.68 | 195.1 | 0.00 | 0 | 0/40 |
| self-many-exact | v47 | 31.34 | 215.1 | 0.00 | 0 | 0/40 |
| self-dict-exact | DuckDB | 5.09 | 26.0 | 0.00 | 0 | 0/40 |
| self-dict-exact | publish-first | 2.28 | 12.6 | 0.00 | 0 | 0/40 |
| self-dict-exact | exact-dense | 2.28 | 12.6 | 0.00 | 0 | 0/40 |
| self-dict-exact | publish-dense | 2.35 | 13.0 | 0.00 | 0 | 0/40 |
| self-dict-exact | v47 | 2.35 | 12.6 | 0.00 | 0 | 0/40 |
| self-spread-exact | DuckDB | 18.78 | 118.1 | 0.00 | 0 | 0/40 |
| self-spread-exact | publish-first | 8.74 | 55.3 | 0.00 | 0 | 0/40 |
| self-spread-exact | exact-dense | 8.92 | 56.5 | 0.00 | 0 | 0/40 |
| self-spread-exact | publish-dense | 9.16 | 57.4 | 0.00 | 0 | 0/40 |
| self-spread-exact | v47 | 8.94 | 56.8 | 0.00 | 0 | 0/40 |
| short-variable-exact | DuckDB | 4.43 | 18.3 | 0.00 | 0 | 0/40 |
| short-variable-exact | publish-first | 4.02 | 23.0 | 0.00 | 0 | 0/40 |
| short-variable-exact | exact-dense | 3.81 | 21.4 | 0.00 | 0 | 0/40 |
| short-variable-exact | publish-dense | 3.91 | 22.6 | 0.00 | 0 | 0/40 |
| short-variable-exact | v47 | 3.88 | 22.7 | 0.00 | 0 | 0/40 |
| short-be2-exact | DuckDB | 3.87 | 15.2 | 0.00 | 0 | 0/40 |
| short-be2-exact | publish-first | 1.67 | 7.5 | 0.00 | 0 | 0/40 |
| short-be2-exact | exact-dense | 1.61 | 7.3 | 0.00 | 0 | 0/40 |
| short-be2-exact | publish-dense | 1.59 | 7.4 | 0.00 | 0 | 0/40 |
| short-be2-exact | v47 | 1.70 | 7.5 | 0.00 | 0 | 0/40 |
| short-le3-exact | DuckDB | 3.57 | 14.2 | 0.00 | 0 | 0/40 |
| short-le3-exact | publish-first | 1.58 | 7.6 | 0.00 | 0 | 0/40 |
| short-le3-exact | exact-dense | 1.55 | 7.5 | 0.00 | 0 | 0/40 |
| short-le3-exact | publish-dense | 1.56 | 7.4 | 0.00 | 0 | 0/40 |
| short-le3-exact | v47 | 1.55 | 7.6 | 0.00 | 0 | 0/40 |
| short-be16-exact | DuckDB | 4.21 | 16.5 | 0.00 | 0 | 0/40 |
| short-be16-exact | publish-first | 4.85 | 29.7 | 0.00 | 0 | 0/40 |
| short-be16-exact | exact-dense | 4.86 | 29.3 | 0.00 | 0 | 0/40 |
| short-be16-exact | publish-dense | 4.73 | 28.4 | 0.00 | 0 | 0/40 |
| short-be16-exact | v47 | 4.84 | 29.6 | 0.00 | 0 | 0/40 |
| short-digits-exact | DuckDB | 3.85 | 14.8 | 0.00 | 0 | 0/40 |
| short-digits-exact | publish-first | 2.61 | 14.8 | 0.00 | 0 | 0/40 |
| short-digits-exact | exact-dense | 2.71 | 14.8 | 0.00 | 0 | 0/40 |
| short-digits-exact | publish-dense | 2.67 | 14.6 | 0.00 | 0 | 0/40 |
| short-digits-exact | v47 | 2.67 | 14.8 | 0.00 | 0 | 0/40 |
| short-collisions-exact | DuckDB | 3.06 | 11.2 | 0.00 | 0 | 0/40 |
| short-collisions-exact | publish-first | 2.60 | 15.7 | 0.00 | 0 | 0/40 |
| short-collisions-exact | exact-dense | 2.62 | 15.6 | 0.00 | 0 | 0/40 |
| short-collisions-exact | publish-dense | 2.59 | 15.6 | 0.00 | 0 | 0/40 |
| short-collisions-exact | v47 | 2.62 | 15.7 | 0.00 | 0 | 0/40 |
| equal-none-small-exact | DuckDB | 3.98 | 17.1 | 0.00 | 0 | 0/40 |
| equal-none-small-exact | publish-first | 3.67 | 21.9 | 0.00 | 0 | 0/40 |
| equal-none-small-exact | exact-dense | 3.75 | 22.1 | 0.00 | 0 | 0/40 |
| equal-none-small-exact | publish-dense | 3.67 | 21.7 | 0.00 | 0 | 0/40 |
| equal-none-small-exact | v47 | 3.61 | 21.6 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | DuckDB | 4.44 | 20.2 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | publish-first | 3.85 | 22.4 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | exact-dense | 3.85 | 22.4 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | publish-dense | 3.91 | 22.0 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | v47 | 3.84 | 22.2 | 0.00 | 0 | 0/40 |
| equal-none-medium-exact | DuckDB | 6.07 | 29.9 | 0.00 | 0 | 0/40 |
| equal-none-medium-exact | publish-first | 4.71 | 26.5 | 0.00 | 0 | 0/40 |
| equal-none-medium-exact | exact-dense | 4.78 | 27.2 | 0.00 | 0 | 0/40 |
| equal-none-medium-exact | publish-dense | 4.82 | 27.3 | 0.00 | 0 | 0/40 |
| equal-none-medium-exact | v47 | 4.72 | 26.7 | 0.00 | 0 | 0/40 |
| equal-none-longer-exact | DuckDB | 10.27 | 56.5 | 0.00 | 0 | 0/40 |
| equal-none-longer-exact | publish-first | 7.22 | 39.9 | 0.00 | 0 | 0/40 |
| equal-none-longer-exact | exact-dense | 7.01 | 39.7 | 0.00 | 0 | 0/40 |
| equal-none-longer-exact | publish-dense | 7.13 | 39.7 | 0.00 | 0 | 0/40 |
| equal-none-longer-exact | v47 | 7.11 | 40.1 | 0.00 | 0 | 0/40 |
| equal-snappy-small-exact | DuckDB | 4.08 | 18.2 | 0.00 | 0 | 0/40 |
| equal-snappy-small-exact | publish-first | 3.83 | 22.3 | 0.00 | 0 | 0/40 |
| equal-snappy-small-exact | exact-dense | 3.84 | 23.0 | 0.00 | 0 | 0/40 |
| equal-snappy-small-exact | publish-dense | 3.79 | 23.0 | 0.00 | 0 | 0/40 |
| equal-snappy-small-exact | v47 | 3.89 | 23.0 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-exact | DuckDB | 5.74 | 27.1 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-exact | publish-first | 4.86 | 27.6 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-exact | exact-dense | 4.62 | 27.1 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-exact | publish-dense | 4.62 | 26.8 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-exact | v47 | 4.72 | 27.2 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | DuckDB | 11.11 | 60.2 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | publish-first | 7.69 | 43.4 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | exact-dense | 7.56 | 42.7 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | publish-dense | 7.56 | 43.0 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | v47 | 7.60 | 43.6 | 0.00 | 0 | 0/40 |
| large-4-exact | DuckDB | 39.70 | 275.5 | 0.00 | 0 | 0/40 |
| large-4-exact | publish-first | 51.19 | 335.2 | 0.00 | 0 | 0/40 |
| large-4-exact | exact-dense | 46.41 | 314.7 | 0.00 | 0 | 0/40 |
| large-4-exact | publish-dense | 43.30 | 304.4 | 0.00 | 0 | 0/40 |
| large-4-exact | v47 | 50.91 | 337.0 | 0.00 | 0 | 0/40 |
| large-12-exact | DuckDB | 122.08 | 923.0 | 0.00 | 0 | 0/40 |
| large-12-exact | publish-first | 234.63 | 1665.2 | 0.00 | 0 | 0/40 |
| large-12-exact | exact-dense | 208.67 | 1524.6 | 0.00 | 0 | 0/40 |
| large-12-exact | publish-dense | 197.71 | 1451.7 | 0.00 | 0 | 0/40 |
| large-12-exact | v47 | 226.20 | 1616.1 | 0.00 | 0 | 0/40 |
| large-17-exact | DuckDB | 213.85 | 1644.3 | 0.00 | 0 | 0/40 |
| large-17-exact | publish-first | 399.71 | 2920.3 | 0.00 | 0 | 0/40 |
| large-17-exact | exact-dense | 362.87 | 2730.8 | 0.00 | 0 | 0/40 |
| large-17-exact | publish-dense | 341.32 | 2551.8 | 0.00 | 0 | 0/40 |
| large-17-exact | v47 | 374.48 | 2747.1 | 0.00 | 0 | 0/40 |
| self-hot-group | DuckDB | 19.43 | 125.5 | 0.00 | 0 | 0/40 |
| self-hot-group | publish-first | 13.36 | 93.6 | 0.00 | 0 | 0/40 |
| self-hot-group | exact-dense | 13.52 | 94.9 | 0.00 | 0 | 0/40 |
| self-hot-group | publish-dense | 13.53 | 94.3 | 0.00 | 0 | 0/40 |
| self-hot-group | v47 | 13.54 | 93.8 | 0.00 | 0 | 0/40 |
| self-spread-group | DuckDB | 20.86 | 129.7 | 0.00 | 0 | 0/40 |
| self-spread-group | publish-first | 13.45 | 87.7 | 0.00 | 0 | 0/40 |
| self-spread-group | exact-dense | 13.92 | 95.8 | 0.00 | 0 | 0/40 |
| self-spread-group | publish-dense | 13.16 | 88.1 | 0.00 | 0 | 0/40 |
| self-spread-group | v47 | 13.45 | 91.6 | 0.00 | 0 | 0/40 |
| self-many-group | DuckDB | 42.14 | 297.7 | 0.00 | 0 | 0/40 |
| self-many-group | publish-first | 45.44 | 315.5 | 0.00 | 0 | 0/40 |
| self-many-group | exact-dense | 45.41 | 317.6 | 0.00 | 0 | 0/40 |
| self-many-group | publish-dense | 46.18 | 320.5 | 0.00 | 0 | 0/40 |
| self-many-group | v47 | 45.57 | 317.3 | 0.00 | 0 | 0/40 |
| self-dict-group | DuckDB | 6.04 | 30.4 | 0.00 | 0 | 0/40 |
| self-dict-group | publish-first | 3.87 | 25.7 | 0.00 | 0 | 0/40 |
| self-dict-group | exact-dense | 3.90 | 25.9 | 0.00 | 0 | 0/40 |
| self-dict-group | publish-dense | 4.02 | 26.7 | 0.00 | 0 | 0/40 |
| self-dict-group | v47 | 3.87 | 25.2 | 0.00 | 0 | 0/40 |

[publish48-a](publish48-a-stats.csv) · [publish48-b](publish48-b-stats.csv)
