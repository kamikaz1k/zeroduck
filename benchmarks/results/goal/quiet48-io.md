### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 29.99 | 218.8 | 0.00 | 0 | 0/40 |
| NYC taxi | control-copy | 10.46 | 78.6 | 0.00 | 0 | 0/40 |
| NYC taxi | direct-index-quiet | 10.80 | 81.8 | 0.00 | 0 | 0/40 |
| NYC taxi | direct-index-next | 10.75 | 80.1 | 0.00 | 0 | 0/40 |
| NYC taxi | v47 | 10.75 | 78.0 | 0.00 | 0 | 0/40 |
| Hits regions | DuckDB | 11.19 | 64.2 | 0.00 | 0 | 0/40 |
| Hits regions | control-copy | 5.43 | 32.9 | 0.00 | 0 | 0/40 |
| Hits regions | direct-index-quiet | 5.42 | 33.7 | 0.00 | 0 | 0/40 |
| Hits regions | direct-index-next | 5.45 | 33.2 | 0.00 | 0 | 0/40 |
| Hits regions | v47 | 5.76 | 34.1 | 0.00 | 0 | 0/40 |
| SF10 lineitem | DuckDB | 116.45 | 901.9 | 0.00 | 0 | 0/40 |
| SF10 lineitem | control-copy | 43.39 | 335.1 | 0.00 | 0 | 0/40 |
| SF10 lineitem | direct-index-quiet | 43.29 | 337.9 | 0.00 | 0 | 0/40 |
| SF10 lineitem | direct-index-next | 45.23 | 345.0 | 0.00 | 0 | 0/40 |
| SF10 lineitem | v47 | 43.97 | 341.2 | 0.00 | 0 | 0/40 |
| Q2 count | DuckDB | 26.55 | 167.4 | 0.00 | 0 | 0/40 |
| Q2 count | control-copy | 3.41 | 22.4 | 0.00 | 0 | 0/40 |
| Q2 count | direct-index-quiet | 3.43 | 22.2 | 0.00 | 0 | 0/40 |
| Q2 count | direct-index-next | 3.49 | 22.9 | 0.00 | 0 | 0/40 |
| Q2 count | v47 | 3.55 | 23.1 | 0.00 | 0 | 0/40 |
| Q8 grouped count | DuckDB | 28.40 | 179.5 | 0.00 | 0 | 0/40 |
| Q8 grouped count | control-copy | 3.18 | 19.5 | 0.00 | 0 | 0/40 |
| Q8 grouped count | direct-index-quiet | 3.20 | 20.4 | 0.00 | 0 | 0/40 |
| Q8 grouped count | direct-index-next | 3.06 | 19.4 | 0.00 | 0 | 0/40 |
| Q8 grouped count | v47 | 3.18 | 20.1 | 0.00 | 0 | 0/40 |
| URL nonempty | DuckDB | 51.17 | 329.1 | 0.00 | 0 | 0/40 |
| URL nonempty | control-copy | 10.39 | 39.9 | 0.00 | 0 | 0/40 |
| URL nonempty | direct-index-quiet | 10.51 | 41.2 | 0.00 | 0 | 0/40 |
| URL nonempty | direct-index-next | 10.29 | 38.4 | 0.00 | 0 | 0/40 |
| URL nonempty | v47 | 10.33 | 38.9 | 0.00 | 0 | 0/40 |
| Title nonempty | DuckDB | 86.93 | 558.1 | 0.00 | 0 | 0/40 |
| Title nonempty | control-copy | 38.20 | 216.1 | 0.00 | 0 | 0/40 |
| Title nonempty | direct-index-quiet | 37.78 | 213.0 | 0.00 | 0 | 0/40 |
| Title nonempty | direct-index-next | 37.90 | 212.9 | 0.00 | 0 | 0/40 |
| Title nonempty | v47 | 37.79 | 210.7 | 0.00 | 0 | 0/40 |
| Model nonempty | DuckDB | 4.69 | 21.2 | 0.00 | 0 | 0/40 |
| Model nonempty | control-copy | 1.05 | 4.5 | 0.00 | 0 | 0/40 |
| Model nonempty | direct-index-quiet | 1.08 | 4.5 | 0.00 | 0 | 0/40 |
| Model nonempty | direct-index-next | 1.06 | 4.4 | 0.00 | 0 | 0/40 |
| Model nonempty | v47 | 1.01 | 4.4 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | DuckDB | 59.15 | 227.5 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | control-copy | 26.74 | 121.6 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | direct-index-quiet | 26.96 | 125.5 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | direct-index-next | 27.21 | 123.9 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | v47 | 27.02 | 124.2 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | DuckDB | 35.59 | 143.2 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | control-copy | 13.23 | 60.9 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | direct-index-quiet | 13.28 | 58.4 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | direct-index-next | 12.97 | 59.0 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | v47 | 13.20 | 58.6 | 0.00 | 0 | 0/40 |
| Q5 distinct users | DuckDB | 322.16 | 2477.3 | 0.00 | 0 | 0/40 |
| Q5 distinct users | control-copy | 110.72 | 764.7 | 0.00 | 0 | 0/40 |
| Q5 distinct users | direct-index-quiet | 110.99 | 757.5 | 0.00 | 0 | 0/40 |
| Q5 distinct users | direct-index-next | 110.18 | 760.5 | 0.00 | 0 | 0/40 |
| Q5 distinct users | v47 | 106.42 | 732.8 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | DuckDB | 410.88 | 3132.4 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | control-copy | 243.90 | 1745.1 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | direct-index-quiet | 253.58 | 1833.8 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | direct-index-next | 250.70 | 1843.0 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | v47 | 268.28 | 1954.4 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | DuckDB | 441.55 | 3400.3 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | control-copy | 291.47 | 2138.6 | 0.00 | 0 | 1/40 |
| Q13 phrase ranking | direct-index-quiet | 280.95 | 2047.0 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | direct-index-next | 260.15 | 1868.8 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | v47 | 264.90 | 1927.9 | 0.00 | 0 | 1/40 |
| Q21 URL contains | DuckDB | 1290.59 | 10059.0 | 0.00 | 0 | 1/40 |
| Q21 URL contains | control-copy | 375.99 | 2944.5 | 0.00 | 0 | 2/40 |
| Q21 URL contains | direct-index-quiet | 380.03 | 2963.3 | 0.00 | 0 | 0/40 |
| Q21 URL contains | direct-index-next | 380.53 | 2982.4 | 0.00 | 0 | 1/40 |
| Q21 URL contains | v47 | 371.16 | 2908.2 | 0.00 | 0 | 0/40 |
| report-Q9-100 | DuckDB | 446.10 | 3374.8 | 0.00 | 0 | 0/40 |
| report-Q9-100 | control-copy | 224.13 | 1498.2 | 0.00 | 0 | 0/40 |
| report-Q9-100 | direct-index-quiet | 208.06 | 1398.1 | 0.00 | 0 | 1/40 |
| report-Q9-100 | direct-index-next | 202.87 | 1371.4 | 0.00 | 0 | 2/40 |
| report-Q9-100 | v47 | 233.01 | 1551.0 | 0.00 | 0 | 1/40 |
| report-Q11-100 | DuckDB | 124.65 | 928.6 | 0.00 | 0 | 1/40 |
| report-Q11-100 | control-copy | 51.29 | 365.9 | 0.00 | 0 | 0/40 |
| report-Q11-100 | direct-index-quiet | 49.84 | 355.0 | 0.00 | 0 | 0/40 |
| report-Q11-100 | direct-index-next | 51.91 | 366.5 | 0.00 | 0 | 0/40 |
| report-Q11-100 | v47 | 52.32 | 373.0 | 0.00 | 0 | 0/40 |
| report-Q14-100 | DuckDB | 909.74 | 7067.5 | 1.85 | 0 | 28/40 |
| report-Q14-100 | control-copy | 424.38 | 3050.6 | 0.00 | 0 | 4/40 |
| report-Q14-100 | direct-index-quiet | 413.68 | 2999.4 | 0.00 | 0 | 5/40 |
| report-Q14-100 | direct-index-next | 371.33 | 2645.7 | 0.00 | 0 | 3/40 |
| report-Q14-100 | v47 | 452.18 | 3289.9 | 0.00 | 0 | 5/40 |
| report-Q15-100 | DuckDB | 570.92 | 4358.2 | 0.00 | 0 | 0/40 |
| report-Q15-100 | control-copy | 370.16 | 2729.2 | 0.00 | 0 | 0/40 |
| report-Q15-100 | direct-index-quiet | 368.49 | 2705.0 | 0.00 | 0 | 0/40 |
| report-Q15-100 | direct-index-next | 355.49 | 2596.2 | 0.00 | 0 | 0/40 |
| report-Q15-100 | v47 | 378.25 | 2770.5 | 0.00 | 0 | 0/40 |

[quiet48-a](quiet48-a-stats.csv) · [quiet48-b](quiet48-b-stats.csv)
