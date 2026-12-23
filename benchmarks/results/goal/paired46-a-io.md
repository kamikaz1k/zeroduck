### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 36.39 | 272.0 | 0.00 | 0 | 0/6 |
| NYC taxi | v46 | 13.81 | 103.6 | 0.00 | 0 | 0/6 |
| NYC taxi | v45 | 13.10 | 97.7 | 0.00 | 0 | 0/6 |
| Hits regions | DuckDB | 10.04 | 61.3 | 0.00 | 0 | 0/6 |
| Hits regions | v46 | 5.68 | 38.3 | 0.00 | 0 | 0/6 |
| Hits regions | v45 | 5.89 | 35.9 | 0.00 | 0 | 0/6 |
| SF10 lineitem | DuckDB | 170.62 | 1235.3 | 0.00 | 0 | 0/6 |
| SF10 lineitem | v46 | 60.30 | 468.1 | 0.00 | 0 | 0/6 |
| SF10 lineitem | v45 | 51.84 | 397.9 | 0.00 | 0 | 0/6 |
| Q2 count | DuckDB | 53.51 | 291.7 | 0.00 | 0 | 0/6 |
| Q2 count | v46 | 8.34 | 47.3 | 0.00 | 0 | 0/6 |
| Q2 count | v45 | 5.19 | 31.5 | 0.00 | 0 | 0/6 |
| Q8 grouped count | DuckDB | 74.61 | 395.8 | 0.00 | 0 | 0/6 |
| Q8 grouped count | v46 | 5.24 | 32.8 | 0.00 | 0 | 0/6 |
| Q8 grouped count | v45 | 5.15 | 29.3 | 0.00 | 0 | 0/6 |
| URL nonempty | DuckDB | 60.98 | 392.1 | 0.00 | 0 | 0/6 |
| URL nonempty | v46 | 30.44 | 196.1 | 0.00 | 0 | 0/6 |
| URL nonempty | v45 | 11.33 | 44.4 | 0.00 | 0 | 0/6 |
| Title nonempty | DuckDB | 80.28 | 526.6 | 0.00 | 0 | 0/6 |
| Title nonempty | v46 | 50.50 | 311.6 | 0.00 | 0 | 0/6 |
| Title nonempty | v45 | 38.60 | 217.1 | 0.00 | 0 | 0/6 |
| Model nonempty | DuckDB | 4.63 | 20.3 | 0.00 | 0 | 0/6 |
| Model nonempty | v46 | 1.05 | 4.3 | 0.00 | 0 | 0/6 |
| Model nonempty | v45 | 1.06 | 4.4 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | DuckDB | 70.16 | 286.0 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | v46 | 44.16 | 222.5 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | v45 | 28.62 | 137.7 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | DuckDB | 45.54 | 200.2 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | v46 | 16.75 | 75.2 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | v45 | 15.60 | 75.1 | 0.00 | 0 | 0/6 |
| Q5 distinct users | DuckDB | 320.90 | 2478.6 | 0.00 | 0 | 0/6 |
| Q5 distinct users | v46 | 119.02 | 829.9 | 0.00 | 0 | 0/6 |
| Q5 distinct users | v45 | 109.08 | 739.6 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | DuckDB | 387.19 | 2961.3 | 0.00 | 0 | 1/6 |
| Q6 distinct phrases | v46 | 240.21 | 1724.7 | 0.00 | 0 | 1/6 |
| Q6 distinct phrases | v45 | 280.99 | 1997.2 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | DuckDB | 506.23 | 3914.9 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | v46 | 307.76 | 2227.0 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | v45 | 390.30 | 2653.3 | 0.00 | 0 | 0/6 |
| Q21 URL contains | DuckDB | 2049.15 | 15703.4 | 0.00 | 0 | 0/6 |
| Q21 URL contains | v46 | 597.13 | 4676.4 | 0.00 | 0 | 0/6 |
| Q21 URL contains | v45 | 581.93 | 4556.4 | 0.00 | 0 | 0/6 |
| report-Q9-100 | DuckDB | 603.81 | 4632.1 | 0.00 | 0 | 0/6 |
| report-Q9-100 | v46 | 501.74 | 3674.0 | 0.00 | 0 | 0/6 |
| report-Q9-100 | v45 | 377.29 | 2610.2 | 0.00 | 0 | 1/6 |
| report-Q11-100 | DuckDB | 198.91 | 1480.4 | 0.00 | 0 | 1/6 |
| report-Q11-100 | v46 | 74.46 | 515.3 | 0.00 | 0 | 0/6 |
| report-Q11-100 | v45 | 135.73 | 952.6 | 0.00 | 0 | 0/6 |
| report-Q14-100 | DuckDB | 1650.96 | 12221.1 | 6.78 | 0 | 5/6 |
| report-Q14-100 | v46 | 618.24 | 4503.9 | 0.00 | 0 | 0/6 |
| report-Q14-100 | v45 | 962.24 | 6809.3 | 0.00 | 0 | 0/6 |
| report-Q15-100 | DuckDB | 1017.31 | 7731.0 | 0.00 | 0 | 0/6 |
| report-Q15-100 | v46 | 546.53 | 4058.2 | 0.00 | 0 | 0/6 |
| report-Q15-100 | v45 | 662.27 | 4710.1 | 0.00 | 0 | 0/6 |

[paired46-a](paired46-a-stats.csv)
