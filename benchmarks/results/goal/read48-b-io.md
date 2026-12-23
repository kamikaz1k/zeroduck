### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | v47 | 13.74 | 99.8 | 0.00 | 0 | 0/12 |
| NYC taxi | DuckDB | 37.94 | 252.3 | 0.00 | 0 | 0/12 |
| NYC taxi | read-ready | 16.84 | 115.9 | 0.00 | 0 | 0/12 |
| NYC taxi | read-next | 12.69 | 96.3 | 0.00 | 0 | 0/12 |
| SF10 lineitem | v47 | 46.99 | 362.9 | 0.00 | 0 | 0/12 |
| SF10 lineitem | DuckDB | 119.56 | 934.5 | 0.00 | 0 | 0/12 |
| SF10 lineitem | read-ready | 44.88 | 349.2 | 0.00 | 0 | 0/12 |
| SF10 lineitem | read-next | 46.63 | 360.2 | 0.00 | 0 | 0/12 |
| Q2 count | v47 | 3.60 | 24.1 | 0.00 | 0 | 0/12 |
| Q2 count | DuckDB | 30.38 | 193.5 | 0.00 | 0 | 0/12 |
| Q2 count | read-ready | 3.81 | 25.2 | 0.00 | 0 | 0/12 |
| Q2 count | read-next | 3.85 | 24.5 | 0.00 | 0 | 0/12 |
| Q8 grouped count | v47 | 3.37 | 21.2 | 0.00 | 0 | 0/12 |
| Q8 grouped count | DuckDB | 29.74 | 197.3 | 0.00 | 0 | 0/12 |
| Q8 grouped count | read-ready | 3.53 | 21.9 | 0.00 | 0 | 0/12 |
| Q8 grouped count | read-next | 3.29 | 20.1 | 0.00 | 0 | 0/12 |
| URL nonempty | v47 | 10.67 | 41.4 | 0.00 | 0 | 0/12 |
| URL nonempty | DuckDB | 50.93 | 327.4 | 0.00 | 0 | 0/12 |
| URL nonempty | read-ready | 10.57 | 44.1 | 0.00 | 0 | 0/12 |
| URL nonempty | read-next | 10.63 | 40.6 | 0.00 | 0 | 0/12 |
| Title nonempty | v47 | 37.40 | 205.7 | 0.00 | 0 | 0/12 |
| Title nonempty | DuckDB | 81.91 | 517.3 | 0.00 | 0 | 0/12 |
| Title nonempty | read-ready | 38.35 | 211.6 | 0.00 | 0 | 0/12 |
| Title nonempty | read-next | 38.79 | 217.6 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | v47 | 30.49 | 144.5 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | DuckDB | 62.17 | 251.5 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | read-ready | 29.79 | 136.0 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | read-next | 29.49 | 141.7 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v47 | 14.61 | 66.0 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | DuckDB | 35.32 | 146.0 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | read-ready | 14.78 | 65.3 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | read-next | 14.46 | 64.6 | 0.00 | 0 | 0/12 |
| Q5 distinct users | v47 | 107.90 | 748.4 | 0.00 | 0 | 0/12 |
| Q5 distinct users | DuckDB | 335.60 | 2601.6 | 0.00 | 0 | 0/12 |
| Q5 distinct users | read-ready | 103.41 | 708.9 | 0.00 | 0 | 0/12 |
| Q5 distinct users | read-next | 118.72 | 809.7 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | v47 | 312.15 | 2283.8 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | DuckDB | 483.28 | 3723.5 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | read-ready | 272.46 | 1993.9 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | read-next | 310.20 | 2257.2 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | v47 | 294.60 | 2144.3 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | DuckDB | 460.31 | 3529.5 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | read-ready | 310.00 | 2305.7 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | read-next | 270.74 | 1991.8 | 0.00 | 0 | 0/12 |
| Q21 URL contains | v47 | 393.00 | 3078.7 | 0.00 | 0 | 0/12 |
| Q21 URL contains | DuckDB | 1281.48 | 10027.6 | 0.00 | 0 | 0/12 |
| Q21 URL contains | read-ready | 418.75 | 3288.0 | 0.00 | 0 | 0/12 |
| Q21 URL contains | read-next | 376.74 | 2960.7 | 0.00 | 0 | 0/12 |
| report-Q15-100 | v47 | 385.32 | 2788.4 | 0.00 | 0 | 5/12 |
| report-Q15-100 | DuckDB | 636.62 | 4901.0 | 0.00 | 0 | 0/12 |
| report-Q15-100 | read-ready | 393.57 | 2872.2 | 0.00 | 0 | 4/12 |
| report-Q15-100 | read-next | 421.90 | 3067.2 | 0.00 | 0 | 4/12 |
| report-Q14-100 | v47 | 397.62 | 2888.2 | 0.00 | 0 | 0/12 |
| report-Q14-100 | DuckDB | 1033.88 | 8005.4 | 6.22 | 0 | 7/12 |
| report-Q14-100 | read-ready | 407.92 | 2947.1 | 0.00 | 0 | 0/12 |
| report-Q14-100 | read-next | 366.45 | 2639.2 | 0.00 | 0 | 0/12 |
| report-Q9-100 | v47 | 215.74 | 1446.9 | 0.00 | 0 | 0/12 |
| report-Q9-100 | DuckDB | 409.38 | 3142.6 | 0.00 | 0 | 0/12 |
| report-Q9-100 | read-ready | 217.73 | 1458.7 | 0.00 | 0 | 0/12 |
| report-Q9-100 | read-next | 216.00 | 1459.3 | 0.00 | 0 | 0/12 |

[read48-b](read48-b-stats.csv)
