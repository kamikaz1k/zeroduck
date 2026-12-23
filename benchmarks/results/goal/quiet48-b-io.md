### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 30.00 | 220.2 | 0.00 | 0 | 0/20 |
| NYC taxi | direct-index-next | 11.19 | 84.5 | 0.00 | 0 | 0/20 |
| NYC taxi | direct-index-quiet | 11.01 | 83.3 | 0.00 | 0 | 0/20 |
| NYC taxi | control-copy | 10.67 | 79.0 | 0.00 | 0 | 0/20 |
| NYC taxi | v47 | 10.60 | 77.6 | 0.00 | 0 | 0/20 |
| Hits regions | DuckDB | 11.92 | 72.3 | 0.00 | 0 | 0/20 |
| Hits regions | direct-index-next | 6.04 | 35.9 | 0.00 | 0 | 0/20 |
| Hits regions | direct-index-quiet | 5.95 | 36.2 | 0.00 | 0 | 0/20 |
| Hits regions | control-copy | 6.04 | 37.9 | 0.00 | 0 | 0/20 |
| Hits regions | v47 | 5.97 | 35.7 | 0.00 | 0 | 0/20 |
| SF10 lineitem | DuckDB | 116.01 | 895.6 | 0.00 | 0 | 0/20 |
| SF10 lineitem | direct-index-next | 42.95 | 335.1 | 0.00 | 0 | 0/20 |
| SF10 lineitem | direct-index-quiet | 42.42 | 332.6 | 0.00 | 0 | 0/20 |
| SF10 lineitem | control-copy | 41.92 | 329.2 | 0.00 | 0 | 0/20 |
| SF10 lineitem | v47 | 42.79 | 336.6 | 0.00 | 0 | 0/20 |
| Q2 count | DuckDB | 26.24 | 166.6 | 0.00 | 0 | 0/20 |
| Q2 count | direct-index-next | 3.36 | 22.0 | 0.00 | 0 | 0/20 |
| Q2 count | direct-index-quiet | 3.32 | 21.8 | 0.00 | 0 | 0/20 |
| Q2 count | control-copy | 3.35 | 22.0 | 0.00 | 0 | 0/20 |
| Q2 count | v47 | 3.37 | 22.4 | 0.00 | 0 | 0/20 |
| Q8 grouped count | DuckDB | 28.09 | 180.8 | 0.00 | 0 | 0/20 |
| Q8 grouped count | direct-index-next | 2.97 | 19.1 | 0.00 | 0 | 0/20 |
| Q8 grouped count | direct-index-quiet | 3.08 | 19.2 | 0.00 | 0 | 0/20 |
| Q8 grouped count | control-copy | 3.08 | 19.5 | 0.00 | 0 | 0/20 |
| Q8 grouped count | v47 | 3.05 | 19.6 | 0.00 | 0 | 0/20 |
| URL nonempty | DuckDB | 51.95 | 332.1 | 0.00 | 0 | 0/20 |
| URL nonempty | direct-index-next | 10.29 | 38.1 | 0.00 | 0 | 0/20 |
| URL nonempty | direct-index-quiet | 10.48 | 39.6 | 0.00 | 0 | 0/20 |
| URL nonempty | control-copy | 10.37 | 39.8 | 0.00 | 0 | 0/20 |
| URL nonempty | v47 | 10.47 | 39.5 | 0.00 | 0 | 0/20 |
| Title nonempty | DuckDB | 93.36 | 580.9 | 0.00 | 0 | 0/20 |
| Title nonempty | direct-index-next | 39.49 | 227.1 | 0.00 | 0 | 0/20 |
| Title nonempty | direct-index-quiet | 38.92 | 217.5 | 0.00 | 0 | 0/20 |
| Title nonempty | control-copy | 38.40 | 216.6 | 0.00 | 0 | 0/20 |
| Title nonempty | v47 | 38.09 | 213.1 | 0.00 | 0 | 0/20 |
| Model nonempty | DuckDB | 4.91 | 21.9 | 0.00 | 0 | 0/20 |
| Model nonempty | direct-index-next | 1.10 | 4.5 | 0.00 | 0 | 0/20 |
| Model nonempty | direct-index-quiet | 1.12 | 4.6 | 0.00 | 0 | 0/20 |
| Model nonempty | control-copy | 1.13 | 4.6 | 0.00 | 0 | 0/20 |
| Model nonempty | v47 | 1.11 | 4.5 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | DuckDB | 59.15 | 232.6 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | direct-index-next | 28.57 | 130.7 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | direct-index-quiet | 28.10 | 129.8 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | control-copy | 28.13 | 127.7 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v47 | 28.48 | 134.0 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | DuckDB | 37.98 | 152.5 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | direct-index-next | 14.11 | 62.8 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | direct-index-quiet | 14.50 | 62.2 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | control-copy | 14.53 | 62.3 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | v47 | 13.69 | 59.5 | 0.00 | 0 | 0/20 |
| Q5 distinct users | DuckDB | 365.92 | 2822.4 | 0.00 | 0 | 0/20 |
| Q5 distinct users | direct-index-next | 118.20 | 822.3 | 0.00 | 0 | 0/20 |
| Q5 distinct users | direct-index-quiet | 116.61 | 785.8 | 0.00 | 0 | 0/20 |
| Q5 distinct users | control-copy | 116.72 | 795.4 | 0.00 | 0 | 0/20 |
| Q5 distinct users | v47 | 118.51 | 812.7 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 416.83 | 3202.2 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | direct-index-next | 265.41 | 1888.0 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | direct-index-quiet | 258.90 | 1861.7 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | control-copy | 250.42 | 1801.7 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v47 | 293.13 | 2132.4 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | DuckDB | 428.71 | 3278.9 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | direct-index-next | 260.01 | 1860.5 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | direct-index-quiet | 273.21 | 1985.7 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | control-copy | 291.47 | 2105.9 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | v47 | 258.09 | 1855.0 | 0.00 | 0 | 0/20 |
| Q21 URL contains | DuckDB | 1300.82 | 10148.5 | 0.00 | 0 | 0/20 |
| Q21 URL contains | direct-index-next | 391.38 | 3062.8 | 0.00 | 0 | 1/20 |
| Q21 URL contains | direct-index-quiet | 373.63 | 2932.5 | 0.00 | 0 | 0/20 |
| Q21 URL contains | control-copy | 362.03 | 2803.0 | 0.00 | 0 | 0/20 |
| Q21 URL contains | v47 | 367.58 | 2881.6 | 0.00 | 0 | 0/20 |
| report-Q15-100 | DuckDB | 574.08 | 4405.5 | 0.00 | 0 | 0/20 |
| report-Q15-100 | direct-index-next | 359.64 | 2626.1 | 0.00 | 0 | 0/20 |
| report-Q15-100 | direct-index-quiet | 370.28 | 2718.7 | 0.00 | 0 | 0/20 |
| report-Q15-100 | control-copy | 381.34 | 2779.7 | 0.00 | 0 | 0/20 |
| report-Q15-100 | v47 | 378.25 | 2770.5 | 0.00 | 0 | 0/20 |
| report-Q14-100 | DuckDB | 866.72 | 6690.2 | 1.62 | 0 | 14/20 |
| report-Q14-100 | direct-index-next | 363.77 | 2619.8 | 0.00 | 0 | 0/20 |
| report-Q14-100 | direct-index-quiet | 382.55 | 2777.5 | 0.00 | 0 | 0/20 |
| report-Q14-100 | control-copy | 388.69 | 2815.4 | 0.00 | 0 | 0/20 |
| report-Q14-100 | v47 | 380.76 | 2733.4 | 0.00 | 0 | 0/20 |
| report-Q11-100 | DuckDB | 124.10 | 939.0 | 0.00 | 0 | 0/20 |
| report-Q11-100 | direct-index-next | 51.48 | 360.9 | 0.00 | 0 | 0/20 |
| report-Q11-100 | direct-index-quiet | 49.34 | 351.5 | 0.00 | 0 | 0/20 |
| report-Q11-100 | control-copy | 50.68 | 357.2 | 0.00 | 0 | 0/20 |
| report-Q11-100 | v47 | 51.00 | 358.2 | 0.00 | 0 | 0/20 |
| report-Q9-100 | DuckDB | 421.02 | 3286.9 | 0.00 | 0 | 0/20 |
| report-Q9-100 | direct-index-next | 198.71 | 1323.7 | 0.00 | 0 | 0/20 |
| report-Q9-100 | direct-index-quiet | 205.55 | 1379.2 | 0.00 | 0 | 0/20 |
| report-Q9-100 | control-copy | 220.38 | 1473.5 | 0.00 | 0 | 0/20 |
| report-Q9-100 | v47 | 225.09 | 1485.9 | 0.00 | 0 | 0/20 |

[quiet48-b](quiet48-b-stats.csv)
