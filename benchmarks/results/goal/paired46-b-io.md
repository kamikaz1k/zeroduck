### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 28.56 | 205.4 | 0.00 | 0 | 0/6 |
| NYC taxi | v46 | 10.97 | 77.8 | 0.00 | 0 | 0/6 |
| NYC taxi | v45 | 10.29 | 77.6 | 0.00 | 0 | 0/6 |
| Hits regions | DuckDB | 8.67 | 51.0 | 0.00 | 0 | 0/6 |
| Hits regions | v46 | 3.91 | 27.0 | 0.00 | 0 | 0/6 |
| Hits regions | v45 | 3.85 | 26.8 | 0.00 | 0 | 0/6 |
| SF10 lineitem | DuckDB | 110.35 | 859.8 | 0.00 | 0 | 0/6 |
| SF10 lineitem | v46 | 42.05 | 327.3 | 0.00 | 0 | 0/6 |
| SF10 lineitem | v45 | 42.54 | 328.6 | 0.00 | 0 | 0/6 |
| Q2 count | DuckDB | 31.34 | 201.9 | 0.00 | 0 | 0/6 |
| Q2 count | v46 | 4.61 | 28.9 | 0.00 | 0 | 0/6 |
| Q2 count | v45 | 4.54 | 29.0 | 0.00 | 0 | 0/6 |
| Q8 grouped count | DuckDB | 36.41 | 223.3 | 0.00 | 0 | 0/6 |
| Q8 grouped count | v46 | 4.26 | 26.0 | 0.00 | 0 | 0/6 |
| Q8 grouped count | v45 | 4.80 | 27.1 | 0.00 | 0 | 0/6 |
| URL nonempty | DuckDB | 73.74 | 486.0 | 0.00 | 0 | 0/6 |
| URL nonempty | v46 | 34.95 | 238.2 | 0.00 | 0 | 0/6 |
| URL nonempty | v45 | 13.33 | 62.1 | 0.00 | 0 | 0/6 |
| Title nonempty | DuckDB | 224.55 | 1384.4 | 0.00 | 0 | 0/6 |
| Title nonempty | v46 | 73.30 | 488.9 | 0.00 | 0 | 0/6 |
| Title nonempty | v45 | 57.05 | 341.3 | 0.00 | 0 | 0/6 |
| Model nonempty | DuckDB | 6.23 | 29.2 | 0.00 | 0 | 0/6 |
| Model nonempty | v46 | 1.47 | 6.4 | 0.00 | 0 | 0/6 |
| Model nonempty | v45 | 1.51 | 6.1 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | DuckDB | 72.06 | 313.3 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | v46 | 36.69 | 188.6 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | v45 | 41.67 | 222.0 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | DuckDB | 37.52 | 159.9 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | v46 | 14.37 | 64.8 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | v45 | 14.15 | 65.5 | 0.00 | 0 | 0/6 |
| Q5 distinct users | DuckDB | 614.45 | 4732.9 | 0.00 | 0 | 0/6 |
| Q5 distinct users | v46 | 183.76 | 1288.8 | 0.00 | 0 | 0/6 |
| Q5 distinct users | v45 | 184.76 | 1267.4 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | DuckDB | 983.54 | 7421.2 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | v46 | 404.53 | 3018.2 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | v45 | 400.76 | 2947.8 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | DuckDB | 1044.14 | 7999.9 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | v46 | 534.12 | 3984.2 | 0.01 | 3 | 3/6 |
| Q13 phrase ranking | v45 | 666.38 | 4836.1 | 0.00 | 0 | 2/6 |
| Q21 URL contains | DuckDB | 3605.91 | 27971.1 | 0.00 | 0 | 1/6 |
| Q21 URL contains | v46 | 916.43 | 7247.9 | 0.00 | 0 | 0/6 |
| Q21 URL contains | v45 | 747.65 | 5876.7 | 0.00 | 0 | 1/6 |
| report-Q15-100 | DuckDB | 1023.37 | 7831.4 | 0.00 | 0 | 0/6 |
| report-Q15-100 | v46 | 707.33 | 5361.0 | 0.00 | 0 | 0/6 |
| report-Q15-100 | v45 | 725.01 | 5221.6 | 0.00 | 0 | 0/6 |
| report-Q14-100 | DuckDB | 1302.55 | 10066.3 | 6.57 | 0 | 4/6 |
| report-Q14-100 | v46 | 641.16 | 4616.0 | 0.00 | 0 | 0/6 |
| report-Q14-100 | v45 | 592.30 | 4159.7 | 0.00 | 0 | 0/6 |
| report-Q11-100 | DuckDB | 169.87 | 1277.9 | 0.00 | 0 | 0/6 |
| report-Q11-100 | v46 | 79.65 | 555.8 | 0.00 | 0 | 0/6 |
| report-Q11-100 | v45 | 77.27 | 558.0 | 0.00 | 0 | 0/6 |
| report-Q9-100 | DuckDB | 604.76 | 4623.2 | 0.00 | 0 | 0/6 |
| report-Q9-100 | v46 | 320.27 | 2216.4 | 0.00 | 0 | 0/6 |
| report-Q9-100 | v45 | 326.87 | 2321.0 | 0.00 | 0 | 0/6 |

[paired46-b](paired46-b-stats.csv)
