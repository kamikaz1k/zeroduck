### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 28.66 | 211.6 | 0.00 | 0 | 0/6 |
| NYC taxi | v36 | 13.04 | 77.4 | 0.00 | 0 | 0/6 |
| NYC taxi | v32 | 25.25 | 151.0 | 0.00 | 0 | 0/6 |
| Hits regions | DuckDB | 8.02 | 50.7 | 0.00 | 0 | 0/6 |
| Hits regions | v36 | 4.21 | 27.6 | 0.00 | 0 | 0/6 |
| Hits regions | v32 | 6.70 | 38.7 | 0.00 | 0 | 0/6 |
| SF10 lineitem | DuckDB | 107.99 | 844.4 | 0.00 | 0 | 0/6 |
| SF10 lineitem | v36 | 58.83 | 352.4 | 0.00 | 0 | 0/6 |
| SF10 lineitem | v32 | 106.38 | 640.4 | 0.00 | 0 | 0/6 |
| Q2 count | DuckDB | 39.24 | 227.9 | 0.00 | 0 | 0/6 |
| Q2 count | v36 | 5.09 | 28.9 | 0.00 | 0 | 0/6 |
| Q2 count | v32 | 27.67 | 210.7 | 0.00 | 0 | 0/6 |
| Q8 grouped count | DuckDB | 26.47 | 171.7 | 0.00 | 0 | 0/6 |
| Q8 grouped count | v36 | 3.00 | 18.5 | 0.00 | 0 | 0/6 |
| Q8 grouped count | v32 | 16.11 | 120.5 | 0.00 | 0 | 0/6 |
| URL nonempty | DuckDB | 52.22 | 323.3 | 0.00 | 0 | 0/6 |
| URL nonempty | v36 | 29.06 | 178.7 | 0.00 | 0 | 0/6 |
| URL nonempty | v32 | 47.52 | 325.9 | 0.00 | 0 | 0/6 |
| Title nonempty | DuckDB | 76.97 | 492.0 | 0.00 | 0 | 0/6 |
| Title nonempty | v36 | 71.98 | 385.8 | 0.00 | 0 | 0/6 |
| Title nonempty | v32 | 87.16 | 441.4 | 0.00 | 0 | 0/6 |
| Model nonempty | DuckDB | 3.65 | 18.3 | 0.00 | 0 | 0/6 |
| Model nonempty | v36 | 1.02 | 3.9 | 0.00 | 0 | 0/6 |
| Model nonempty | v32 | 2.43 | 14.4 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | DuckDB | 52.99 | 209.1 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | v36 | 32.70 | 162.7 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | v32 | 89.91 | 204.4 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | DuckDB | 33.14 | 130.9 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | v36 | 16.10 | 71.6 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | v32 | 46.25 | 108.6 | 0.00 | 0 | 0/6 |
| Q5 distinct users | DuckDB | 354.39 | 2718.6 | 0.00 | 0 | 0/6 |
| Q5 distinct users | v36 | 258.79 | 1881.4 | 0.00 | 0 | 0/6 |
| Q5 distinct users | v32 | 414.93 | 3171.4 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | DuckDB | 440.92 | 3358.6 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | v36 | 315.09 | 2246.1 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | v32 | 580.62 | 4402.1 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | DuckDB | 396.52 | 3049.1 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | v36 | 365.77 | 2440.2 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | v32 | 540.10 | 3781.4 | 0.00 | 0 | 0/6 |
| Q21 URL contains | DuckDB | 1220.94 | 9434.4 | 0.00 | 0 | 1/6 |
| Q21 URL contains | v36 | 432.86 | 3310.4 | 0.00 | 0 | 1/6 |
| Q21 URL contains | v32 | 1145.79 | 8760.9 | 0.00 | 0 | 1/6 |

[v36-panel](v36-panel-stats.csv)
