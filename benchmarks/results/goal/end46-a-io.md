### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 61.74 | 241.9 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | slot-end | 28.42 | 135.0 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | slot-eight | 32.64 | 148.3 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | slot-sixteen | 41.51 | 196.2 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | span-int | 28.36 | 136.9 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | DuckDB | 35.15 | 140.4 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | slot-end | 13.01 | 58.7 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | slot-eight | 16.11 | 74.6 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | slot-sixteen | 22.39 | 103.5 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | span-int | 12.71 | 57.7 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | DuckDB | 465.49 | 3506.8 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | slot-end | 412.90 | 3028.4 | 0.00 | 0 | 1/10 |
| Q6 distinct phrases | slot-eight | 324.66 | 2343.8 | 0.00 | 0 | 1/10 |
| Q6 distinct phrases | slot-sixteen | 279.32 | 2010.7 | 0.00 | 0 | 1/10 |
| Q6 distinct phrases | span-int | 356.19 | 2591.7 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | DuckDB | 784.33 | 5987.9 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | slot-end | 497.54 | 3736.0 | 0.00 | 0 | 1/10 |
| Q13 phrase ranking | slot-eight | 321.77 | 2295.6 | 0.00 | 0 | 1/10 |
| Q13 phrase ranking | slot-sixteen | 354.27 | 2575.9 | 0.00 | 0 | 1/10 |
| Q13 phrase ranking | span-int | 341.15 | 2495.2 | 0.00 | 0 | 1/10 |
| report-Q14-100 | DuckDB | 1430.05 | 11042.2 | 1.56 | 0 | 7/10 |
| report-Q14-100 | slot-end | 606.10 | 4277.4 | 0.00 | 0 | 1/10 |
| report-Q14-100 | slot-eight | 622.38 | 4562.6 | 0.00 | 0 | 0/10 |
| report-Q14-100 | slot-sixteen | 550.87 | 4046.7 | 0.00 | 0 | 1/10 |
| report-Q14-100 | span-int | 583.03 | 4296.9 | 0.00 | 0 | 1/10 |
| report-Q15-100 | DuckDB | 888.01 | 6817.9 | 0.00 | 0 | 0/10 |
| report-Q15-100 | slot-end | 628.07 | 4571.9 | 0.00 | 0 | 0/10 |
| report-Q15-100 | slot-eight | 571.65 | 4309.6 | 0.00 | 0 | 0/10 |
| report-Q15-100 | slot-sixteen | 517.34 | 3840.5 | 0.00 | 0 | 0/10 |
| report-Q15-100 | span-int | 508.08 | 3814.6 | 0.00 | 0 | 0/10 |
| phrases8 | DuckDB | 47.57 | 301.7 | 0.00 | 0 | 0/10 |
| phrases8 | slot-end | 35.39 | 187.3 | 0.00 | 0 | 0/10 |
| phrases8 | slot-eight | 39.31 | 218.4 | 0.00 | 0 | 0/10 |
| phrases8 | slot-sixteen | 45.56 | 277.7 | 0.00 | 0 | 0/10 |
| phrases8 | span-int | 34.56 | 185.7 | 0.00 | 0 | 0/10 |
| top8 | DuckDB | 43.35 | 282.4 | 0.00 | 0 | 0/10 |
| top8 | slot-end | 39.00 | 198.6 | 0.00 | 0 | 0/10 |
| top8 | slot-eight | 37.24 | 199.3 | 0.00 | 0 | 0/10 |
| top8 | slot-sixteen | 44.90 | 246.3 | 0.00 | 0 | 0/10 |
| top8 | span-int | 34.38 | 173.4 | 0.00 | 0 | 0/10 |
| report-Q14-8 | DuckDB | 127.30 | 856.5 | 0.00 | 0 | 1/10 |
| report-Q14-8 | slot-end | 65.97 | 360.0 | 0.00 | 0 | 0/10 |
| report-Q14-8 | slot-eight | 70.13 | 422.3 | 0.00 | 0 | 0/10 |
| report-Q14-8 | slot-sixteen | 86.42 | 497.0 | 0.00 | 0 | 0/10 |
| report-Q14-8 | span-int | 55.68 | 297.8 | 0.00 | 0 | 0/10 |
| report-Q15-8 | DuckDB | 71.54 | 476.9 | 0.00 | 0 | 0/10 |
| report-Q15-8 | slot-end | 55.80 | 292.2 | 0.00 | 0 | 0/10 |
| report-Q15-8 | slot-eight | 62.69 | 334.2 | 0.00 | 0 | 0/10 |
| report-Q15-8 | slot-sixteen | 72.99 | 419.8 | 0.00 | 0 | 0/10 |
| report-Q15-8 | span-int | 56.66 | 306.3 | 0.00 | 0 | 0/10 |
| exact-URL-8 | DuckDB | 228.50 | 1608.5 | 0.00 | 0 | 0/10 |
| exact-URL-8 | slot-end | 160.19 | 1028.2 | 0.00 | 0 | 0/10 |
| exact-URL-8 | slot-eight | 256.15 | 1773.8 | 0.00 | 0 | 0/10 |
| exact-URL-8 | slot-sixteen | 206.24 | 1154.8 | 0.00 | 0 | 0/10 |
| exact-URL-8 | span-int | 160.68 | 978.0 | 0.00 | 0 | 0/10 |
| exact-Title-8 | DuckDB | 213.99 | 1470.7 | 0.00 | 0 | 0/10 |
| exact-Title-8 | slot-end | 149.48 | 908.6 | 0.00 | 0 | 0/10 |
| exact-Title-8 | slot-eight | 148.14 | 955.9 | 0.00 | 0 | 0/10 |
| exact-Title-8 | slot-sixteen | 154.57 | 992.2 | 0.00 | 0 | 0/10 |
| exact-Title-8 | span-int | 152.85 | 952.2 | 0.00 | 0 | 0/10 |
| exact-MobilePhoneModel-8 | DuckDB | 7.92 | 30.5 | 0.00 | 0 | 0/10 |
| exact-MobilePhoneModel-8 | slot-end | 1.81 | 6.6 | 0.00 | 0 | 0/10 |
| exact-MobilePhoneModel-8 | slot-eight | 1.82 | 6.7 | 0.00 | 0 | 0/10 |
| exact-MobilePhoneModel-8 | slot-sixteen | 1.72 | 6.6 | 0.00 | 0 | 0/10 |
| exact-MobilePhoneModel-8 | span-int | 1.61 | 6.3 | 0.00 | 0 | 0/10 |
| self-many-group | DuckDB | 60.88 | 399.6 | 0.00 | 0 | 0/10 |
| self-many-group | slot-end | 58.14 | 388.2 | 0.00 | 0 | 0/10 |
| self-many-group | slot-eight | 56.52 | 387.5 | 0.00 | 0 | 0/10 |
| self-many-group | slot-sixteen | 66.50 | 474.0 | 0.00 | 0 | 0/10 |
| self-many-group | span-int | 65.80 | 440.0 | 0.00 | 0 | 0/10 |
| self-spread-group | DuckDB | 26.78 | 167.9 | 0.00 | 0 | 0/10 |
| self-spread-group | slot-end | 16.16 | 115.4 | 0.00 | 0 | 0/10 |
| self-spread-group | slot-eight | 15.50 | 105.4 | 0.00 | 0 | 0/10 |
| self-spread-group | slot-sixteen | 16.24 | 111.6 | 0.00 | 0 | 0/10 |
| self-spread-group | span-int | 16.04 | 104.8 | 0.00 | 0 | 0/10 |
| self-dict-group | DuckDB | 10.54 | 50.0 | 0.00 | 0 | 0/10 |
| self-dict-group | slot-end | 5.41 | 32.0 | 0.00 | 0 | 0/10 |
| self-dict-group | slot-eight | 6.27 | 35.7 | 0.00 | 0 | 0/10 |
| self-dict-group | slot-sixteen | 6.42 | 34.7 | 0.00 | 0 | 0/10 |
| self-dict-group | span-int | 5.33 | 33.0 | 0.00 | 0 | 0/10 |
| self-hot-group | DuckDB | 47.12 | 293.0 | 0.00 | 0 | 0/10 |
| self-hot-group | slot-end | 18.40 | 118.1 | 0.00 | 0 | 0/10 |
| self-hot-group | slot-eight | 26.08 | 175.0 | 0.00 | 0 | 0/10 |
| self-hot-group | slot-sixteen | 28.91 | 197.6 | 0.00 | 0 | 0/10 |
| self-hot-group | span-int | 23.28 | 155.6 | 0.00 | 0 | 0/10 |
| short-be3-group | DuckDB | 5.77 | 21.8 | 0.00 | 0 | 0/10 |
| short-be3-group | slot-end | 3.56 | 18.2 | 0.00 | 0 | 0/10 |
| short-be3-group | slot-eight | 3.99 | 17.9 | 0.00 | 0 | 0/10 |
| short-be3-group | slot-sixteen | 4.19 | 18.5 | 0.00 | 0 | 0/10 |
| short-be3-group | span-int | 4.07 | 20.2 | 0.00 | 0 | 0/10 |
| short-le3-group | DuckDB | 6.28 | 23.5 | 0.00 | 0 | 0/10 |
| short-le3-group | slot-end | 3.98 | 17.7 | 0.00 | 0 | 0/10 |
| short-le3-group | slot-eight | 3.53 | 15.3 | 0.00 | 0 | 0/10 |
| short-le3-group | slot-sixteen | 3.86 | 18.7 | 0.00 | 0 | 0/10 |
| short-le3-group | span-int | 3.87 | 17.2 | 0.00 | 0 | 0/10 |
| mix-dense | DuckDB | 8.55 | 37.0 | 0.00 | 0 | 0/10 |
| mix-dense | slot-end | 16.75 | 110.9 | 0.00 | 0 | 0/10 |
| mix-dense | slot-eight | 17.09 | 115.1 | 0.00 | 0 | 0/10 |
| mix-dense | slot-sixteen | 21.07 | 135.4 | 0.00 | 0 | 0/10 |
| mix-dense | span-int | 16.59 | 111.7 | 0.00 | 0 | 0/10 |
| mix-low | DuckDB | 12.86 | 68.7 | 0.00 | 0 | 0/10 |
| mix-low | slot-end | 22.01 | 127.7 | 0.00 | 0 | 0/10 |
| mix-low | slot-eight | 18.11 | 107.9 | 0.00 | 0 | 0/10 |
| mix-low | slot-sixteen | 17.74 | 105.4 | 0.00 | 0 | 0/10 |
| mix-low | span-int | 16.24 | 95.6 | 0.00 | 0 | 0/10 |
| mix-high | DuckDB | 18.44 | 95.7 | 0.00 | 0 | 0/10 |
| mix-high | slot-end | 31.73 | 213.3 | 0.00 | 0 | 0/10 |
| mix-high | slot-eight | 23.52 | 140.9 | 0.00 | 0 | 0/10 |
| mix-high | slot-sixteen | 24.27 | 129.2 | 0.00 | 0 | 0/10 |
| mix-high | span-int | 22.66 | 138.9 | 0.00 | 0 | 0/10 |
| mix-both | DuckDB | 10.68 | 57.0 | 0.00 | 0 | 0/10 |
| mix-both | slot-end | 15.62 | 93.4 | 0.00 | 0 | 0/10 |
| mix-both | slot-eight | 15.24 | 90.4 | 0.00 | 0 | 0/10 |
| mix-both | slot-sixteen | 15.51 | 90.5 | 0.00 | 0 | 0/10 |
| mix-both | span-int | 15.61 | 91.7 | 0.00 | 0 | 0/10 |
| mix-long | DuckDB | 23.90 | 146.9 | 0.00 | 0 | 0/10 |
| mix-long | slot-end | 27.52 | 174.1 | 0.00 | 0 | 0/10 |
| mix-long | slot-eight | 22.19 | 140.4 | 0.00 | 0 | 0/10 |
| mix-long | slot-sixteen | 21.27 | 133.9 | 0.00 | 0 | 0/10 |
| mix-long | span-int | 19.88 | 120.4 | 0.00 | 0 | 0/10 |
| mix-many | DuckDB | 15.40 | 86.8 | 0.00 | 0 | 0/10 |
| mix-many | slot-end | 27.33 | 167.4 | 0.00 | 0 | 0/10 |
| mix-many | slot-eight | 26.02 | 159.2 | 0.00 | 0 | 0/10 |
| mix-many | slot-sixteen | 21.26 | 130.5 | 0.00 | 0 | 0/10 |
| mix-many | span-int | 21.62 | 133.0 | 0.00 | 0 | 0/10 |
| distinct-wide | DuckDB | 35.56 | 236.5 | 0.00 | 0 | 5/10 |
| distinct-wide | slot-end | 17.13 | 97.4 | 0.00 | 0 | 0/10 |
| distinct-wide | slot-eight | 19.05 | 92.5 | 0.00 | 0 | 0/10 |
| distinct-wide | slot-sixteen | 18.67 | 114.2 | 0.00 | 0 | 0/10 |
| distinct-wide | span-int | 20.27 | 119.9 | 0.00 | 0 | 0/10 |
| composite-wide | DuckDB | 22.76 | 151.4 | 0.00 | 0 | 0/10 |
| composite-wide | slot-end | 33.48 | 202.2 | 0.00 | 0 | 0/10 |
| composite-wide | slot-eight | 27.39 | 158.8 | 0.00 | 0 | 0/10 |
| composite-wide | slot-sixteen | 26.96 | 156.4 | 0.00 | 0 | 0/10 |
| composite-wide | span-int | 28.77 | 171.9 | 0.00 | 0 | 0/10 |

[end46-a](end46-a-stats.csv)
