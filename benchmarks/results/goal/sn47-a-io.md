### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 39.45 | 289.5 | 0.00 | 0 | 0/8 |
| NYC taxi | page-broadcast | 11.43 | 85.6 | 0.00 | 0 | 0/8 |
| NYC taxi | page-periodic | 10.96 | 83.2 | 0.00 | 0 | 0/8 |
| NYC taxi | page-order | 15.16 | 108.6 | 0.00 | 0 | 0/8 |
| Hits regions | DuckDB | 15.84 | 90.5 | 0.00 | 0 | 0/8 |
| Hits regions | page-broadcast | 5.45 | 33.1 | 0.00 | 0 | 0/8 |
| Hits regions | page-periodic | 5.57 | 28.8 | 0.00 | 0 | 0/8 |
| Hits regions | page-order | 6.27 | 36.1 | 0.00 | 0 | 0/8 |
| SF10 lineitem | DuckDB | 136.02 | 1058.6 | 0.00 | 0 | 0/8 |
| SF10 lineitem | page-broadcast | 48.35 | 380.2 | 0.00 | 0 | 0/8 |
| SF10 lineitem | page-periodic | 48.14 | 377.1 | 0.00 | 0 | 0/8 |
| SF10 lineitem | page-order | 46.97 | 368.6 | 0.00 | 0 | 0/8 |
| Q2 count | DuckDB | 26.08 | 166.3 | 0.00 | 0 | 0/8 |
| Q2 count | page-broadcast | 3.44 | 23.3 | 0.00 | 0 | 0/8 |
| Q2 count | page-periodic | 3.50 | 22.9 | 0.00 | 0 | 0/8 |
| Q2 count | page-order | 3.27 | 22.1 | 0.00 | 0 | 0/8 |
| Q8 grouped count | DuckDB | 26.84 | 171.8 | 0.00 | 0 | 0/8 |
| Q8 grouped count | page-broadcast | 2.94 | 19.0 | 0.00 | 0 | 0/8 |
| Q8 grouped count | page-periodic | 2.88 | 19.0 | 0.00 | 0 | 0/8 |
| Q8 grouped count | page-order | 2.88 | 18.6 | 0.00 | 0 | 0/8 |
| URL nonempty | DuckDB | 48.39 | 304.3 | 0.00 | 0 | 0/8 |
| URL nonempty | page-broadcast | 10.25 | 38.5 | 0.00 | 0 | 0/8 |
| URL nonempty | page-periodic | 10.50 | 38.8 | 0.00 | 0 | 0/8 |
| URL nonempty | page-order | 10.17 | 37.5 | 0.00 | 0 | 0/8 |
| Title nonempty | DuckDB | 85.43 | 514.3 | 0.00 | 0 | 0/8 |
| Title nonempty | page-broadcast | 40.78 | 215.6 | 0.00 | 0 | 0/8 |
| Title nonempty | page-periodic | 41.38 | 240.9 | 0.00 | 0 | 0/8 |
| Title nonempty | page-order | 38.69 | 216.2 | 0.00 | 0 | 0/8 |
| Model nonempty | DuckDB | 4.04 | 19.2 | 0.00 | 0 | 0/8 |
| Model nonempty | page-broadcast | 0.95 | 4.1 | 0.00 | 0 | 0/8 |
| Model nonempty | page-periodic | 0.92 | 4.0 | 0.00 | 0 | 0/8 |
| Model nonempty | page-order | 0.90 | 4.0 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | DuckDB | 53.60 | 219.8 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | page-broadcast | 24.88 | 114.4 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | page-periodic | 26.84 | 127.9 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | page-order | 28.32 | 129.2 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | DuckDB | 42.43 | 189.4 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | page-broadcast | 15.06 | 70.6 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | page-periodic | 16.15 | 75.4 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | page-order | 16.26 | 72.6 | 0.00 | 0 | 0/8 |
| Q5 distinct users | DuckDB | 363.31 | 2800.4 | 0.00 | 0 | 0/8 |
| Q5 distinct users | page-broadcast | 126.14 | 857.5 | 0.00 | 0 | 0/8 |
| Q5 distinct users | page-periodic | 116.92 | 800.8 | 0.00 | 0 | 0/8 |
| Q5 distinct users | page-order | 126.88 | 834.9 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | DuckDB | 381.46 | 2922.4 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | page-broadcast | 245.86 | 1770.0 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | page-periodic | 218.46 | 1574.2 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | page-order | 230.51 | 1679.6 | 0.00 | 0 | 0/8 |
| Q13 phrase ranking | DuckDB | 420.63 | 3220.6 | 0.00 | 0 | 0/8 |
| Q13 phrase ranking | page-broadcast | 271.75 | 1973.7 | 0.00 | 0 | 0/8 |
| Q13 phrase ranking | page-periodic | 233.08 | 1683.8 | 0.00 | 0 | 0/8 |
| Q13 phrase ranking | page-order | 247.32 | 1808.2 | 0.00 | 0 | 0/8 |
| Q21 URL contains | DuckDB | 1259.30 | 9832.2 | 0.00 | 0 | 1/8 |
| Q21 URL contains | page-broadcast | 508.88 | 3980.0 | 0.00 | 0 | 1/8 |
| Q21 URL contains | page-periodic | 364.82 | 2846.4 | 0.00 | 0 | 0/8 |
| Q21 URL contains | page-order | 398.19 | 3088.1 | 0.00 | 0 | 0/8 |
| report-Q14-100 | DuckDB | 1150.66 | 8839.2 | 9.91 | 0 | 7/8 |
| report-Q14-100 | page-broadcast | 505.84 | 3672.4 | 0.00 | 0 | 0/8 |
| report-Q14-100 | page-periodic | 441.00 | 3137.5 | 0.00 | 0 | 0/8 |
| report-Q14-100 | page-order | 435.43 | 3161.4 | 0.00 | 0 | 0/8 |
| report-Q15-100 | DuckDB | 654.60 | 5022.1 | 0.00 | 0 | 0/8 |
| report-Q15-100 | page-broadcast | 421.25 | 3118.7 | 0.00 | 0 | 1/8 |
| report-Q15-100 | page-periodic | 374.74 | 2782.3 | 0.00 | 0 | 0/8 |
| report-Q15-100 | page-order | 404.67 | 3018.2 | 0.00 | 0 | 1/8 |
| report-Q9-100 | DuckDB | 417.18 | 3189.4 | 0.00 | 0 | 0/8 |
| report-Q9-100 | page-broadcast | 218.29 | 1475.7 | 0.00 | 0 | 0/8 |
| report-Q9-100 | page-periodic | 239.88 | 1643.8 | 0.00 | 0 | 0/8 |
| report-Q9-100 | page-order | 224.33 | 1494.6 | 0.00 | 0 | 0/8 |
| report-Q11-100 | DuckDB | 112.41 | 845.9 | 0.00 | 0 | 0/8 |
| report-Q11-100 | page-broadcast | 55.06 | 385.4 | 0.00 | 0 | 0/8 |
| report-Q11-100 | page-periodic | 52.59 | 373.2 | 0.00 | 0 | 0/8 |
| report-Q11-100 | page-order | 53.03 | 383.8 | 0.00 | 0 | 0/8 |
| phrases8 | DuckDB | 37.97 | 233.3 | 0.00 | 0 | 0/8 |
| phrases8 | page-broadcast | 25.84 | 139.7 | 0.00 | 0 | 0/8 |
| phrases8 | page-periodic | 25.26 | 139.6 | 0.00 | 0 | 0/8 |
| phrases8 | page-order | 27.13 | 155.7 | 0.00 | 0 | 0/8 |
| top8 | DuckDB | 39.54 | 246.8 | 0.00 | 0 | 0/8 |
| top8 | page-broadcast | 30.49 | 157.6 | 0.00 | 0 | 0/8 |
| top8 | page-periodic | 29.40 | 146.1 | 0.00 | 0 | 0/8 |
| top8 | page-order | 30.75 | 154.0 | 0.00 | 0 | 0/8 |
| report-Q11-8 | DuckDB | 13.85 | 71.0 | 0.00 | 0 | 0/8 |
| report-Q11-8 | page-broadcast | 8.67 | 44.0 | 0.00 | 0 | 0/8 |
| report-Q11-8 | page-periodic | 8.41 | 42.4 | 0.00 | 0 | 0/8 |
| report-Q11-8 | page-order | 9.41 | 45.3 | 0.00 | 0 | 0/8 |
| report-Q14-8 | DuckDB | 73.64 | 495.3 | 0.00 | 0 | 0/8 |
| report-Q14-8 | page-broadcast | 44.64 | 229.5 | 0.00 | 0 | 0/8 |
| report-Q14-8 | page-periodic | 44.03 | 234.1 | 0.00 | 0 | 0/8 |
| report-Q14-8 | page-order | 45.34 | 241.6 | 0.00 | 0 | 0/8 |
| report-Q15-8 | DuckDB | 55.42 | 358.0 | 0.00 | 0 | 0/8 |
| report-Q15-8 | page-broadcast | 47.57 | 238.7 | 0.00 | 0 | 0/8 |
| report-Q15-8 | page-periodic | 47.40 | 241.4 | 0.00 | 0 | 0/8 |
| report-Q15-8 | page-order | 48.53 | 247.0 | 0.00 | 0 | 0/8 |
| Title-dense-SNAPPY-count | DuckDB | 44.67 | 295.8 | 0.00 | 0 | 0/8 |
| Title-dense-SNAPPY-count | page-broadcast | 30.30 | 194.1 | 0.00 | 0 | 0/8 |
| Title-dense-SNAPPY-count | page-periodic | 30.78 | 195.5 | 0.00 | 0 | 0/8 |
| Title-dense-SNAPPY-count | page-order | 30.50 | 197.3 | 0.00 | 0 | 0/8 |
| self-many-group | DuckDB | 46.61 | 323.5 | 0.00 | 0 | 0/8 |
| self-many-group | page-broadcast | 44.39 | 310.8 | 0.00 | 0 | 0/8 |
| self-many-group | page-periodic | 42.76 | 308.8 | 0.00 | 0 | 0/8 |
| self-many-group | page-order | 42.93 | 308.4 | 0.00 | 0 | 0/8 |
| pairs-shuffled | DuckDB | 27.57 | 194.5 | 0.00 | 0 | 0/8 |
| pairs-shuffled | page-broadcast | 19.83 | 118.5 | 0.00 | 0 | 0/8 |
| pairs-shuffled | page-periodic | 19.39 | 115.5 | 0.00 | 0 | 0/8 |
| pairs-shuffled | page-order | 20.10 | 118.7 | 0.00 | 0 | 0/8 |

[sn47-a](sn47-a-stats.csv)
