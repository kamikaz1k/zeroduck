### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 37.72 | 273.0 | 0.00 | 0 | 0/12 |
| NYC taxi | v42 | 13.99 | 101.3 | 0.00 | 0 | 0/12 |
| NYC taxi | v32 | 27.23 | 171.3 | 0.00 | 0 | 0/12 |
| Hits regions | DuckDB | 9.58 | 58.2 | 0.00 | 0 | 0/12 |
| Hits regions | v42 | 4.56 | 31.7 | 0.00 | 0 | 0/12 |
| Hits regions | v32 | 7.49 | 42.4 | 0.00 | 0 | 0/12 |
| SF10 lineitem | DuckDB | 118.02 | 922.5 | 0.00 | 0 | 0/12 |
| SF10 lineitem | v42 | 45.41 | 354.9 | 0.00 | 0 | 0/12 |
| SF10 lineitem | v32 | 110.64 | 684.2 | 0.00 | 0 | 0/12 |
| Q2 count | DuckDB | 30.02 | 184.2 | 0.00 | 0 | 0/12 |
| Q2 count | v42 | 3.96 | 26.6 | 0.00 | 0 | 0/12 |
| Q2 count | v32 | 22.92 | 171.7 | 0.00 | 0 | 0/12 |
| Q8 grouped count | DuckDB | 29.05 | 187.3 | 0.00 | 0 | 0/12 |
| Q8 grouped count | v42 | 3.25 | 21.2 | 0.00 | 0 | 0/12 |
| Q8 grouped count | v32 | 17.70 | 133.5 | 0.00 | 0 | 0/12 |
| URL nonempty | DuckDB | 56.85 | 365.1 | 0.00 | 0 | 0/12 |
| URL nonempty | v42 | 11.30 | 46.0 | 0.00 | 0 | 0/12 |
| URL nonempty | v32 | 61.32 | 362.2 | 0.00 | 0 | 0/12 |
| Title nonempty | DuckDB | 106.04 | 697.2 | 0.00 | 0 | 0/12 |
| Title nonempty | v42 | 41.65 | 256.5 | 0.00 | 0 | 0/12 |
| Title nonempty | v32 | 99.47 | 504.2 | 0.00 | 0 | 0/12 |
| Model nonempty | DuckDB | 4.76 | 22.2 | 0.00 | 0 | 0/12 |
| Model nonempty | v42 | 1.16 | 5.0 | 0.00 | 0 | 0/12 |
| Model nonempty | v32 | 3.38 | 17.1 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | DuckDB | 54.46 | 219.6 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | v42 | 25.69 | 114.9 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | v32 | 92.85 | 215.0 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | DuckDB | 35.21 | 143.0 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v42 | 12.52 | 59.2 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v32 | 49.38 | 116.2 | 0.00 | 0 | 0/12 |
| Q5 distinct users | DuckDB | 315.69 | 2378.6 | 0.00 | 0 | 0/12 |
| Q5 distinct users | v42 | 115.03 | 799.7 | 0.00 | 0 | 0/12 |
| Q5 distinct users | v32 | 406.91 | 3085.6 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | DuckDB | 430.34 | 3295.4 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | v42 | 291.73 | 2076.7 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | v32 | 593.40 | 4438.7 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | DuckDB | 434.41 | 3331.2 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | v42 | 331.79 | 2160.7 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | v32 | 757.93 | 5353.5 | 0.00 | 0 | 0/12 |
| Q21 URL contains | DuckDB | 1426.54 | 10791.7 | 0.00 | 0 | 2/12 |
| Q21 URL contains | v42 | 437.12 | 3399.2 | 0.00 | 0 | 1/12 |
| Q21 URL contains | v32 | 1174.59 | 9065.5 | 0.00 | 0 | 1/12 |

[v42-apple-a](v42-apple-a-stats.csv) · [v42-apple-b](v42-apple-b-stats.csv)
