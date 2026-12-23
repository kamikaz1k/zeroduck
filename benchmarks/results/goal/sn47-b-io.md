### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 30.09 | 222.9 | 0.00 | 0 | 0/8 |
| NYC taxi | page-periodic | 10.23 | 77.3 | 0.00 | 0 | 0/8 |
| NYC taxi | page-broadcast | 9.91 | 75.1 | 0.00 | 0 | 0/8 |
| NYC taxi | page-order | 9.98 | 76.2 | 0.00 | 0 | 0/8 |
| Hits regions | DuckDB | 10.78 | 66.6 | 0.00 | 0 | 0/8 |
| Hits regions | page-periodic | 4.98 | 33.0 | 0.00 | 0 | 0/8 |
| Hits regions | page-broadcast | 4.51 | 29.7 | 0.00 | 0 | 0/8 |
| Hits regions | page-order | 5.27 | 34.7 | 0.00 | 0 | 0/8 |
| SF10 lineitem | DuckDB | 114.38 | 883.5 | 0.00 | 0 | 0/8 |
| SF10 lineitem | page-periodic | 45.12 | 328.2 | 0.00 | 0 | 0/8 |
| SF10 lineitem | page-broadcast | 46.71 | 366.1 | 0.00 | 0 | 0/8 |
| SF10 lineitem | page-order | 44.40 | 349.2 | 0.00 | 0 | 0/8 |
| Q2 count | DuckDB | 27.09 | 174.4 | 0.00 | 0 | 0/8 |
| Q2 count | page-periodic | 3.60 | 24.7 | 0.00 | 0 | 0/8 |
| Q2 count | page-broadcast | 3.70 | 24.4 | 0.00 | 0 | 0/8 |
| Q2 count | page-order | 3.36 | 22.9 | 0.00 | 0 | 0/8 |
| Q8 grouped count | DuckDB | 30.92 | 208.8 | 0.00 | 0 | 0/8 |
| Q8 grouped count | page-periodic | 3.24 | 20.0 | 0.00 | 0 | 0/8 |
| Q8 grouped count | page-broadcast | 3.04 | 19.6 | 0.00 | 0 | 0/8 |
| Q8 grouped count | page-order | 3.56 | 21.9 | 0.00 | 0 | 0/8 |
| URL nonempty | DuckDB | 45.41 | 296.3 | 0.00 | 0 | 0/8 |
| URL nonempty | page-periodic | 10.09 | 36.9 | 0.00 | 0 | 0/8 |
| URL nonempty | page-broadcast | 10.23 | 37.1 | 0.00 | 0 | 0/8 |
| URL nonempty | page-order | 10.17 | 36.6 | 0.00 | 0 | 0/8 |
| Title nonempty | DuckDB | 79.30 | 486.5 | 0.00 | 0 | 0/8 |
| Title nonempty | page-periodic | 36.58 | 205.6 | 0.00 | 0 | 0/8 |
| Title nonempty | page-broadcast | 35.97 | 199.1 | 0.00 | 0 | 0/8 |
| Title nonempty | page-order | 36.21 | 199.4 | 0.00 | 0 | 0/8 |
| Model nonempty | DuckDB | 5.45 | 25.6 | 0.00 | 0 | 0/8 |
| Model nonempty | page-periodic | 1.27 | 5.0 | 0.00 | 0 | 0/8 |
| Model nonempty | page-broadcast | 1.16 | 5.1 | 0.00 | 0 | 0/8 |
| Model nonempty | page-order | 1.11 | 5.0 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | DuckDB | 58.56 | 234.2 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | page-periodic | 30.09 | 138.4 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | page-broadcast | 27.39 | 133.3 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | page-order | 27.69 | 129.2 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | DuckDB | 36.18 | 149.3 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | page-periodic | 13.86 | 60.8 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | page-broadcast | 13.73 | 62.6 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | page-order | 13.94 | 64.2 | 0.00 | 0 | 0/8 |
| Q5 distinct users | DuckDB | 381.56 | 2918.5 | 0.00 | 0 | 0/8 |
| Q5 distinct users | page-periodic | 118.06 | 800.9 | 0.00 | 0 | 0/8 |
| Q5 distinct users | page-broadcast | 103.06 | 724.4 | 0.00 | 0 | 0/8 |
| Q5 distinct users | page-order | 130.64 | 875.0 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | DuckDB | 630.81 | 4796.8 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | page-periodic | 325.38 | 2358.3 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | page-broadcast | 279.55 | 2019.0 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | page-order | 350.36 | 2588.8 | 0.00 | 0 | 0/8 |
| Q13 phrase ranking | DuckDB | 493.44 | 3797.6 | 0.00 | 0 | 0/8 |
| Q13 phrase ranking | page-periodic | 341.91 | 2464.3 | 0.00 | 0 | 0/8 |
| Q13 phrase ranking | page-broadcast | 375.06 | 2760.8 | 0.00 | 0 | 0/8 |
| Q13 phrase ranking | page-order | 309.98 | 2292.4 | 0.00 | 0 | 0/8 |
| Q21 URL contains | DuckDB | 1200.73 | 9426.0 | 0.00 | 0 | 0/8 |
| Q21 URL contains | page-periodic | 367.15 | 2857.3 | 0.00 | 0 | 0/8 |
| Q21 URL contains | page-broadcast | 363.60 | 2837.2 | 0.00 | 0 | 0/8 |
| Q21 URL contains | page-order | 361.41 | 2818.0 | 0.00 | 0 | 0/8 |
| pairs-shuffled | DuckDB | 28.31 | 196.0 | 0.00 | 0 | 0/8 |
| pairs-shuffled | page-periodic | 19.49 | 117.5 | 0.00 | 0 | 0/8 |
| pairs-shuffled | page-broadcast | 19.55 | 117.1 | 0.00 | 0 | 0/8 |
| pairs-shuffled | page-order | 20.18 | 121.2 | 0.00 | 0 | 0/8 |
| self-many-group | DuckDB | 48.82 | 339.6 | 0.00 | 0 | 0/8 |
| self-many-group | page-periodic | 66.18 | 444.9 | 0.00 | 0 | 0/8 |
| self-many-group | page-broadcast | 61.44 | 434.0 | 0.00 | 0 | 0/8 |
| self-many-group | page-order | 54.27 | 380.7 | 0.00 | 0 | 0/8 |
| Title-dense-SNAPPY-count | DuckDB | 43.43 | 282.4 | 0.00 | 0 | 0/8 |
| Title-dense-SNAPPY-count | page-periodic | 31.64 | 204.2 | 0.00 | 0 | 0/8 |
| Title-dense-SNAPPY-count | page-broadcast | 31.98 | 201.7 | 0.00 | 0 | 0/8 |
| Title-dense-SNAPPY-count | page-order | 31.26 | 203.9 | 0.00 | 0 | 0/8 |
| report-Q15-8 | DuckDB | 59.42 | 401.7 | 0.00 | 0 | 0/8 |
| report-Q15-8 | page-periodic | 51.39 | 270.7 | 0.00 | 0 | 0/8 |
| report-Q15-8 | page-broadcast | 63.38 | 336.2 | 0.00 | 0 | 0/8 |
| report-Q15-8 | page-order | 55.53 | 286.3 | 0.00 | 0 | 0/8 |
| report-Q14-8 | DuckDB | 89.69 | 569.7 | 0.00 | 0 | 0/8 |
| report-Q14-8 | page-periodic | 46.44 | 256.5 | 0.00 | 0 | 0/8 |
| report-Q14-8 | page-broadcast | 47.07 | 255.9 | 0.00 | 0 | 0/8 |
| report-Q14-8 | page-order | 50.53 | 271.5 | 0.00 | 0 | 0/8 |
| report-Q11-8 | DuckDB | 13.23 | 67.4 | 0.00 | 0 | 0/8 |
| report-Q11-8 | page-periodic | 8.67 | 43.5 | 0.00 | 0 | 0/8 |
| report-Q11-8 | page-broadcast | 8.97 | 44.4 | 0.00 | 0 | 0/8 |
| report-Q11-8 | page-order | 8.91 | 45.4 | 0.00 | 0 | 0/8 |
| top8 | DuckDB | 39.03 | 251.3 | 0.00 | 0 | 0/8 |
| top8 | page-periodic | 29.93 | 146.5 | 0.00 | 0 | 0/8 |
| top8 | page-broadcast | 29.79 | 144.6 | 0.00 | 0 | 0/8 |
| top8 | page-order | 31.12 | 151.7 | 0.00 | 0 | 0/8 |
| phrases8 | DuckDB | 38.36 | 241.7 | 0.00 | 0 | 0/8 |
| phrases8 | page-periodic | 27.24 | 148.4 | 0.00 | 0 | 0/8 |
| phrases8 | page-broadcast | 28.57 | 152.5 | 0.00 | 0 | 0/8 |
| phrases8 | page-order | 29.64 | 159.1 | 0.00 | 0 | 0/8 |
| report-Q11-100 | DuckDB | 113.44 | 854.0 | 0.00 | 0 | 0/8 |
| report-Q11-100 | page-periodic | 52.06 | 365.2 | 0.00 | 0 | 0/8 |
| report-Q11-100 | page-broadcast | 53.34 | 387.4 | 0.00 | 0 | 0/8 |
| report-Q11-100 | page-order | 55.49 | 397.9 | 0.00 | 0 | 0/8 |
| report-Q9-100 | DuckDB | 477.25 | 3674.1 | 0.00 | 0 | 0/8 |
| report-Q9-100 | page-periodic | 275.63 | 1882.6 | 0.00 | 0 | 1/8 |
| report-Q9-100 | page-broadcast | 226.55 | 1514.5 | 0.00 | 0 | 1/8 |
| report-Q9-100 | page-order | 224.53 | 1502.5 | 0.00 | 0 | 0/8 |
| report-Q15-100 | DuckDB | 632.96 | 4865.9 | 0.00 | 0 | 0/8 |
| report-Q15-100 | page-periodic | 401.20 | 2944.6 | 0.00 | 0 | 1/8 |
| report-Q15-100 | page-broadcast | 473.95 | 3562.4 | 0.00 | 0 | 1/8 |
| report-Q15-100 | page-order | 495.54 | 3633.8 | 0.00 | 0 | 1/8 |
| report-Q14-100 | DuckDB | 922.97 | 7041.3 | 0.86 | 0 | 5/8 |
| report-Q14-100 | page-periodic | 478.84 | 3570.9 | 0.00 | 0 | 0/8 |
| report-Q14-100 | page-broadcast | 510.89 | 3716.2 | 0.00 | 0 | 0/8 |
| report-Q14-100 | page-order | 425.13 | 3139.3 | 0.00 | 0 | 0/8 |

[sn47-b](sn47-b-stats.csv)
