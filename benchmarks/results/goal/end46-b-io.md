### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 70.93 | 303.8 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | slot-sixteen | 58.28 | 282.1 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | slot-eight | 35.53 | 168.0 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | slot-end | 34.74 | 162.9 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | span-int | 33.03 | 165.9 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | DuckDB | 45.14 | 203.3 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | slot-sixteen | 30.54 | 149.3 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | slot-eight | 25.65 | 118.6 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | slot-end | 18.44 | 76.3 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | span-int | 20.93 | 90.3 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | DuckDB | 554.73 | 4238.0 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | slot-sixteen | 257.61 | 1889.6 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | slot-eight | 280.97 | 2036.5 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | slot-end | 312.66 | 2270.5 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | span-int | 323.98 | 2360.9 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | DuckDB | 901.39 | 6958.1 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | slot-sixteen | 386.43 | 2813.0 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | slot-eight | 318.82 | 2235.0 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | slot-end | 345.25 | 2506.3 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | span-int | 373.41 | 2707.5 | 0.00 | 0 | 0/10 |
| composite-wide | DuckDB | 26.05 | 158.3 | 0.00 | 0 | 0/10 |
| composite-wide | slot-sixteen | 37.94 | 234.1 | 0.00 | 0 | 0/10 |
| composite-wide | slot-eight | 41.92 | 266.3 | 0.00 | 0 | 0/10 |
| composite-wide | slot-end | 37.00 | 228.2 | 0.00 | 0 | 0/10 |
| composite-wide | span-int | 36.54 | 229.7 | 0.00 | 0 | 0/10 |
| distinct-wide | DuckDB | 38.35 | 243.3 | 0.00 | 0 | 0/10 |
| distinct-wide | slot-sixteen | 15.44 | 89.1 | 0.00 | 0 | 0/10 |
| distinct-wide | slot-eight | 17.13 | 100.6 | 0.00 | 0 | 0/10 |
| distinct-wide | slot-end | 22.95 | 118.3 | 0.00 | 0 | 0/10 |
| distinct-wide | span-int | 17.27 | 96.8 | 0.00 | 0 | 0/10 |
| mix-many | DuckDB | 18.15 | 101.7 | 0.00 | 0 | 0/10 |
| mix-many | slot-sixteen | 30.61 | 194.5 | 0.00 | 0 | 0/10 |
| mix-many | slot-eight | 22.41 | 139.9 | 0.00 | 0 | 0/10 |
| mix-many | slot-end | 32.67 | 214.2 | 0.00 | 0 | 0/10 |
| mix-many | span-int | 34.56 | 232.6 | 0.00 | 0 | 0/10 |
| mix-long | DuckDB | 20.78 | 123.8 | 0.00 | 0 | 0/10 |
| mix-long | slot-sixteen | 23.10 | 145.4 | 0.00 | 0 | 0/10 |
| mix-long | slot-eight | 22.11 | 132.0 | 0.00 | 0 | 0/10 |
| mix-long | slot-end | 25.09 | 148.3 | 0.00 | 0 | 0/10 |
| mix-long | span-int | 20.02 | 125.6 | 0.00 | 0 | 0/10 |
| mix-both | DuckDB | 14.35 | 77.9 | 0.00 | 0 | 0/10 |
| mix-both | slot-sixteen | 19.11 | 115.5 | 0.00 | 0 | 0/10 |
| mix-both | slot-eight | 19.58 | 118.3 | 0.00 | 0 | 0/10 |
| mix-both | slot-end | 22.71 | 137.8 | 0.00 | 0 | 0/10 |
| mix-both | span-int | 39.58 | 268.8 | 0.00 | 0 | 0/10 |
| mix-high | DuckDB | 12.61 | 70.9 | 0.00 | 0 | 0/10 |
| mix-high | slot-sixteen | 17.13 | 102.3 | 0.00 | 0 | 0/10 |
| mix-high | slot-eight | 17.64 | 105.8 | 0.00 | 0 | 0/10 |
| mix-high | slot-end | 18.11 | 110.5 | 0.00 | 0 | 0/10 |
| mix-high | span-int | 17.70 | 108.2 | 0.00 | 0 | 0/10 |
| mix-low | DuckDB | 16.44 | 90.4 | 0.00 | 0 | 0/10 |
| mix-low | slot-sixteen | 18.74 | 111.6 | 0.00 | 0 | 0/10 |
| mix-low | slot-eight | 17.99 | 107.6 | 0.00 | 0 | 0/10 |
| mix-low | slot-end | 18.39 | 110.9 | 0.00 | 0 | 0/10 |
| mix-low | span-int | 18.06 | 106.9 | 0.00 | 0 | 0/10 |
| mix-dense | DuckDB | 7.20 | 31.5 | 0.00 | 0 | 0/10 |
| mix-dense | slot-sixteen | 13.69 | 87.2 | 0.00 | 0 | 0/10 |
| mix-dense | slot-eight | 12.77 | 81.9 | 0.00 | 0 | 0/10 |
| mix-dense | slot-end | 13.11 | 85.6 | 0.00 | 0 | 0/10 |
| mix-dense | span-int | 12.33 | 78.2 | 0.00 | 0 | 0/10 |
| short-le3-group | DuckDB | 7.20 | 25.7 | 0.00 | 0 | 0/10 |
| short-le3-group | slot-sixteen | 3.51 | 17.2 | 0.00 | 0 | 0/10 |
| short-le3-group | slot-eight | 4.27 | 19.3 | 0.00 | 0 | 0/10 |
| short-le3-group | slot-end | 3.97 | 16.7 | 0.00 | 0 | 0/10 |
| short-le3-group | span-int | 4.00 | 18.2 | 0.00 | 0 | 0/10 |
| short-be3-group | DuckDB | 8.79 | 34.9 | 0.00 | 0 | 0/10 |
| short-be3-group | slot-sixteen | 5.87 | 27.9 | 0.00 | 0 | 0/10 |
| short-be3-group | slot-eight | 6.48 | 29.1 | 0.00 | 0 | 0/10 |
| short-be3-group | slot-end | 6.32 | 35.8 | 0.00 | 0 | 0/10 |
| short-be3-group | span-int | 5.68 | 26.9 | 0.00 | 0 | 0/10 |
| self-hot-group | DuckDB | 22.31 | 141.3 | 0.00 | 0 | 0/10 |
| self-hot-group | slot-sixteen | 15.33 | 101.5 | 0.00 | 0 | 0/10 |
| self-hot-group | slot-eight | 14.96 | 101.0 | 0.00 | 0 | 0/10 |
| self-hot-group | slot-end | 18.75 | 120.4 | 0.00 | 0 | 0/10 |
| self-hot-group | span-int | 14.80 | 99.7 | 0.00 | 0 | 0/10 |
| self-dict-group | DuckDB | 15.05 | 79.9 | 0.00 | 0 | 0/10 |
| self-dict-group | slot-sixteen | 6.45 | 41.9 | 0.00 | 0 | 0/10 |
| self-dict-group | slot-eight | 7.55 | 43.5 | 0.00 | 0 | 0/10 |
| self-dict-group | slot-end | 7.51 | 42.5 | 0.00 | 0 | 0/10 |
| self-dict-group | span-int | 7.62 | 44.3 | 0.00 | 0 | 0/10 |
| self-spread-group | DuckDB | 25.47 | 160.4 | 0.00 | 0 | 0/10 |
| self-spread-group | slot-sixteen | 17.52 | 110.3 | 0.00 | 0 | 0/10 |
| self-spread-group | slot-eight | 16.70 | 109.9 | 0.00 | 0 | 0/10 |
| self-spread-group | slot-end | 17.71 | 108.0 | 0.00 | 0 | 0/10 |
| self-spread-group | span-int | 16.08 | 107.4 | 0.00 | 0 | 0/10 |
| self-many-group | DuckDB | 46.89 | 325.0 | 0.00 | 0 | 0/10 |
| self-many-group | slot-sixteen | 58.89 | 399.0 | 0.00 | 0 | 0/10 |
| self-many-group | slot-eight | 55.16 | 381.6 | 0.00 | 0 | 0/10 |
| self-many-group | slot-end | 52.80 | 364.8 | 0.00 | 0 | 0/10 |
| self-many-group | span-int | 54.16 | 375.7 | 0.00 | 0 | 0/10 |
| exact-MobilePhoneModel-8 | DuckDB | 5.73 | 24.7 | 0.00 | 0 | 0/10 |
| exact-MobilePhoneModel-8 | slot-sixteen | 1.40 | 5.7 | 0.00 | 0 | 0/10 |
| exact-MobilePhoneModel-8 | slot-eight | 1.43 | 5.8 | 0.00 | 0 | 0/10 |
| exact-MobilePhoneModel-8 | slot-end | 1.44 | 5.6 | 0.00 | 0 | 0/10 |
| exact-MobilePhoneModel-8 | span-int | 1.32 | 5.6 | 0.00 | 0 | 0/10 |
| exact-Title-8 | DuckDB | 212.79 | 1434.9 | 0.00 | 0 | 0/10 |
| exact-Title-8 | slot-sixteen | 167.63 | 1034.0 | 0.00 | 0 | 0/10 |
| exact-Title-8 | slot-eight | 150.91 | 935.1 | 0.00 | 0 | 0/10 |
| exact-Title-8 | slot-end | 144.51 | 875.8 | 0.00 | 0 | 0/10 |
| exact-Title-8 | span-int | 168.26 | 1075.6 | 0.00 | 0 | 0/10 |
| exact-URL-8 | DuckDB | 174.07 | 1195.1 | 0.00 | 0 | 0/10 |
| exact-URL-8 | slot-sixteen | 129.70 | 787.0 | 0.00 | 0 | 0/10 |
| exact-URL-8 | slot-eight | 167.51 | 1073.7 | 0.00 | 0 | 0/10 |
| exact-URL-8 | slot-end | 141.84 | 873.7 | 0.00 | 0 | 0/10 |
| exact-URL-8 | span-int | 148.96 | 937.9 | 0.00 | 0 | 0/10 |
| report-Q15-8 | DuckDB | 72.32 | 470.4 | 0.00 | 0 | 0/10 |
| report-Q15-8 | slot-sixteen | 85.18 | 464.9 | 0.00 | 0 | 0/10 |
| report-Q15-8 | slot-eight | 59.66 | 350.3 | 0.00 | 0 | 0/10 |
| report-Q15-8 | slot-end | 59.19 | 318.3 | 0.00 | 0 | 0/10 |
| report-Q15-8 | span-int | 55.84 | 305.5 | 0.00 | 0 | 0/10 |
| report-Q14-8 | DuckDB | 85.39 | 588.4 | 0.00 | 0 | 0/10 |
| report-Q14-8 | slot-sixteen | 62.94 | 358.1 | 0.00 | 0 | 0/10 |
| report-Q14-8 | slot-eight | 56.74 | 317.7 | 0.00 | 0 | 0/10 |
| report-Q14-8 | slot-end | 54.29 | 302.6 | 0.00 | 0 | 0/10 |
| report-Q14-8 | span-int | 53.31 | 277.5 | 0.00 | 0 | 0/10 |
| top8 | DuckDB | 51.68 | 311.4 | 0.00 | 0 | 0/10 |
| top8 | slot-sixteen | 46.19 | 255.6 | 0.00 | 0 | 0/10 |
| top8 | slot-eight | 40.13 | 217.6 | 0.00 | 0 | 0/10 |
| top8 | slot-end | 37.44 | 194.4 | 0.00 | 0 | 0/10 |
| top8 | span-int | 38.48 | 196.7 | 0.00 | 0 | 0/10 |
| phrases8 | DuckDB | 42.43 | 283.9 | 0.00 | 0 | 0/10 |
| phrases8 | slot-sixteen | 43.15 | 240.5 | 0.00 | 0 | 0/10 |
| phrases8 | slot-eight | 37.29 | 205.3 | 0.00 | 0 | 0/10 |
| phrases8 | slot-end | 31.08 | 175.5 | 0.00 | 0 | 0/10 |
| phrases8 | span-int | 30.66 | 178.7 | 0.00 | 0 | 0/10 |
| report-Q15-100 | DuckDB | 661.92 | 5104.7 | 0.00 | 0 | 0/10 |
| report-Q15-100 | slot-sixteen | 419.99 | 3072.3 | 0.00 | 0 | 0/10 |
| report-Q15-100 | slot-eight | 388.77 | 2876.4 | 0.00 | 0 | 0/10 |
| report-Q15-100 | slot-end | 459.92 | 3408.2 | 0.00 | 0 | 0/10 |
| report-Q15-100 | span-int | 494.00 | 3703.3 | 0.00 | 0 | 0/10 |
| report-Q14-100 | DuckDB | 1620.89 | 12534.4 | 56.25 | 0 | 9/10 |
| report-Q14-100 | slot-sixteen | 563.66 | 4200.2 | 0.00 | 0 | 0/10 |
| report-Q14-100 | slot-eight | 720.03 | 5443.0 | 0.00 | 0 | 0/10 |
| report-Q14-100 | slot-end | 607.09 | 4510.5 | 0.00 | 0 | 0/10 |
| report-Q14-100 | span-int | 577.01 | 4135.3 | 0.00 | 0 | 0/10 |

[end46-b](end46-b-stats.csv)
