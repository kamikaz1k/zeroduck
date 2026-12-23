### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 29.95 | 218.0 | 0.00 | 0 | 0/20 |
| NYC taxi | control-copy | 10.41 | 78.6 | 0.00 | 0 | 0/20 |
| NYC taxi | direct-index-quiet | 10.41 | 77.9 | 0.00 | 0 | 0/20 |
| NYC taxi | direct-index-next | 10.41 | 78.3 | 0.00 | 0 | 0/20 |
| NYC taxi | v47 | 10.97 | 78.9 | 0.00 | 0 | 0/20 |
| Hits regions | DuckDB | 10.65 | 62.6 | 0.00 | 0 | 0/20 |
| Hits regions | control-copy | 4.92 | 32.0 | 0.00 | 0 | 0/20 |
| Hits regions | direct-index-quiet | 4.94 | 32.1 | 0.00 | 0 | 0/20 |
| Hits regions | direct-index-next | 4.70 | 31.9 | 0.00 | 0 | 0/20 |
| Hits regions | v47 | 5.20 | 32.8 | 0.00 | 0 | 0/20 |
| SF10 lineitem | DuckDB | 119.69 | 923.3 | 0.00 | 0 | 0/20 |
| SF10 lineitem | control-copy | 44.93 | 348.4 | 0.00 | 0 | 0/20 |
| SF10 lineitem | direct-index-quiet | 45.26 | 352.1 | 0.00 | 0 | 0/20 |
| SF10 lineitem | direct-index-next | 46.08 | 351.6 | 0.00 | 0 | 0/20 |
| SF10 lineitem | v47 | 44.77 | 346.3 | 0.00 | 0 | 0/20 |
| Q2 count | DuckDB | 26.99 | 173.1 | 0.00 | 0 | 0/20 |
| Q2 count | control-copy | 3.45 | 23.0 | 0.00 | 0 | 0/20 |
| Q2 count | direct-index-quiet | 3.51 | 23.7 | 0.00 | 0 | 0/20 |
| Q2 count | direct-index-next | 3.59 | 24.9 | 0.00 | 0 | 0/20 |
| Q2 count | v47 | 3.65 | 24.4 | 0.00 | 0 | 0/20 |
| Q8 grouped count | DuckDB | 29.08 | 178.3 | 0.00 | 0 | 0/20 |
| Q8 grouped count | control-copy | 3.30 | 19.8 | 0.00 | 0 | 0/20 |
| Q8 grouped count | direct-index-quiet | 3.33 | 21.3 | 0.00 | 0 | 0/20 |
| Q8 grouped count | direct-index-next | 3.24 | 20.3 | 0.00 | 0 | 0/20 |
| Q8 grouped count | v47 | 3.31 | 20.2 | 0.00 | 0 | 0/20 |
| URL nonempty | DuckDB | 50.69 | 317.9 | 0.00 | 0 | 0/20 |
| URL nonempty | control-copy | 10.56 | 40.0 | 0.00 | 0 | 0/20 |
| URL nonempty | direct-index-quiet | 10.67 | 41.2 | 0.00 | 0 | 0/20 |
| URL nonempty | direct-index-next | 10.32 | 42.4 | 0.00 | 0 | 0/20 |
| URL nonempty | v47 | 10.24 | 38.1 | 0.00 | 0 | 0/20 |
| Title nonempty | DuckDB | 78.88 | 526.3 | 0.00 | 0 | 0/20 |
| Title nonempty | control-copy | 37.29 | 215.4 | 0.00 | 0 | 0/20 |
| Title nonempty | direct-index-quiet | 36.72 | 210.2 | 0.00 | 0 | 0/20 |
| Title nonempty | direct-index-next | 37.05 | 208.3 | 0.00 | 0 | 0/20 |
| Title nonempty | v47 | 37.28 | 207.6 | 0.00 | 0 | 0/20 |
| Model nonempty | DuckDB | 4.54 | 20.1 | 0.00 | 0 | 0/20 |
| Model nonempty | control-copy | 0.99 | 4.3 | 0.00 | 0 | 0/20 |
| Model nonempty | direct-index-quiet | 1.01 | 4.4 | 0.00 | 0 | 0/20 |
| Model nonempty | direct-index-next | 1.01 | 4.4 | 0.00 | 0 | 0/20 |
| Model nonempty | v47 | 1.01 | 4.3 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | DuckDB | 57.70 | 224.8 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | control-copy | 25.83 | 120.0 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | direct-index-quiet | 25.64 | 121.6 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | direct-index-next | 25.15 | 116.8 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v47 | 25.45 | 116.1 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | DuckDB | 33.92 | 138.5 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | control-copy | 12.31 | 55.8 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | direct-index-quiet | 12.50 | 57.3 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | direct-index-next | 12.63 | 56.9 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | v47 | 12.38 | 56.7 | 0.00 | 0 | 0/20 |
| Q5 distinct users | DuckDB | 298.92 | 2294.8 | 0.00 | 0 | 0/20 |
| Q5 distinct users | control-copy | 105.06 | 726.7 | 0.00 | 0 | 0/20 |
| Q5 distinct users | direct-index-quiet | 106.58 | 739.7 | 0.00 | 0 | 0/20 |
| Q5 distinct users | direct-index-next | 104.10 | 727.7 | 0.00 | 0 | 0/20 |
| Q5 distinct users | v47 | 100.40 | 699.3 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 404.00 | 3080.5 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | control-copy | 238.40 | 1701.3 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | direct-index-quiet | 242.62 | 1784.7 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | direct-index-next | 236.30 | 1728.8 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v47 | 239.16 | 1748.8 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | DuckDB | 460.34 | 3521.7 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | control-copy | 291.94 | 2145.0 | 0.00 | 0 | 1/20 |
| Q13 phrase ranking | direct-index-quiet | 290.89 | 2067.6 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | direct-index-next | 260.17 | 1872.8 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | v47 | 268.59 | 1964.0 | 0.00 | 0 | 1/20 |
| Q21 URL contains | DuckDB | 1280.13 | 10059.0 | 0.00 | 0 | 1/20 |
| Q21 URL contains | control-copy | 388.59 | 3045.6 | 0.00 | 0 | 2/20 |
| Q21 URL contains | direct-index-quiet | 403.37 | 3140.6 | 0.00 | 0 | 0/20 |
| Q21 URL contains | direct-index-next | 363.62 | 2840.7 | 0.00 | 0 | 0/20 |
| Q21 URL contains | v47 | 373.36 | 2910.9 | 0.00 | 0 | 0/20 |
| report-Q9-100 | DuckDB | 470.35 | 3616.5 | 0.00 | 0 | 0/20 |
| report-Q9-100 | control-copy | 233.98 | 1584.6 | 0.00 | 0 | 0/20 |
| report-Q9-100 | direct-index-quiet | 223.19 | 1511.0 | 0.00 | 0 | 1/20 |
| report-Q9-100 | direct-index-next | 210.53 | 1400.2 | 0.00 | 0 | 2/20 |
| report-Q9-100 | v47 | 241.09 | 1608.7 | 0.00 | 0 | 1/20 |
| report-Q11-100 | DuckDB | 125.86 | 928.6 | 0.00 | 0 | 1/20 |
| report-Q11-100 | control-copy | 53.02 | 375.0 | 0.00 | 0 | 0/20 |
| report-Q11-100 | direct-index-quiet | 50.25 | 359.2 | 0.00 | 0 | 0/20 |
| report-Q11-100 | direct-index-next | 52.42 | 372.2 | 0.00 | 0 | 0/20 |
| report-Q11-100 | v47 | 56.11 | 396.7 | 0.00 | 0 | 0/20 |
| report-Q14-100 | DuckDB | 949.33 | 7347.8 | 2.75 | 0 | 14/20 |
| report-Q14-100 | control-copy | 458.94 | 3347.0 | 0.00 | 0 | 4/20 |
| report-Q14-100 | direct-index-quiet | 432.54 | 3084.9 | 0.00 | 0 | 5/20 |
| report-Q14-100 | direct-index-next | 380.86 | 2715.5 | 0.00 | 0 | 3/20 |
| report-Q14-100 | v47 | 494.93 | 3620.4 | 0.00 | 0 | 5/20 |
| report-Q15-100 | DuckDB | 570.13 | 4355.8 | 0.00 | 0 | 0/20 |
| report-Q15-100 | control-copy | 367.39 | 2683.9 | 0.00 | 0 | 0/20 |
| report-Q15-100 | direct-index-quiet | 361.80 | 2662.8 | 0.00 | 0 | 0/20 |
| report-Q15-100 | direct-index-next | 351.01 | 2553.1 | 0.00 | 0 | 0/20 |
| report-Q15-100 | v47 | 387.80 | 2853.3 | 0.00 | 0 | 0/20 |

[quiet48-a](quiet48-a-stats.csv)
