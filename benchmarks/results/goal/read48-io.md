### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | v47 | 14.07 | 102.3 | 0.00 | 0 | 0/24 |
| NYC taxi | DuckDB | 38.42 | 264.7 | 0.00 | 0 | 0/24 |
| NYC taxi | read-next | 13.83 | 104.7 | 0.00 | 0 | 0/24 |
| NYC taxi | read-ready | 15.25 | 111.6 | 0.00 | 0 | 0/24 |
| SF10 lineitem | v47 | 48.41 | 372.9 | 0.00 | 0 | 0/24 |
| SF10 lineitem | DuckDB | 129.50 | 1007.4 | 0.00 | 0 | 0/24 |
| SF10 lineitem | read-next | 49.80 | 388.3 | 0.00 | 0 | 0/24 |
| SF10 lineitem | read-ready | 47.21 | 359.9 | 0.00 | 0 | 0/24 |
| Q2 count | v47 | 4.21 | 27.1 | 0.00 | 0 | 0/24 |
| Q2 count | DuckDB | 31.06 | 195.5 | 0.00 | 0 | 0/24 |
| Q2 count | read-next | 4.18 | 28.1 | 0.00 | 0 | 0/24 |
| Q2 count | read-ready | 4.34 | 27.4 | 0.00 | 0 | 0/24 |
| Q8 grouped count | v47 | 3.64 | 21.9 | 0.00 | 0 | 0/24 |
| Q8 grouped count | DuckDB | 32.17 | 201.6 | 0.00 | 0 | 0/24 |
| Q8 grouped count | read-next | 3.49 | 22.0 | 0.00 | 0 | 0/24 |
| Q8 grouped count | read-ready | 3.57 | 22.1 | 0.00 | 0 | 0/24 |
| URL nonempty | v47 | 10.59 | 40.3 | 0.00 | 0 | 0/24 |
| URL nonempty | DuckDB | 50.09 | 322.3 | 0.00 | 0 | 0/24 |
| URL nonempty | read-next | 10.50 | 39.0 | 0.00 | 0 | 0/24 |
| URL nonempty | read-ready | 10.56 | 44.1 | 0.00 | 0 | 0/24 |
| Title nonempty | v47 | 37.54 | 206.5 | 0.00 | 0 | 0/24 |
| Title nonempty | DuckDB | 81.91 | 525.8 | 0.00 | 0 | 0/24 |
| Title nonempty | read-next | 38.26 | 212.4 | 0.00 | 0 | 0/24 |
| Title nonempty | read-ready | 37.94 | 214.5 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | v47 | 30.41 | 154.1 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | DuckDB | 63.22 | 261.9 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | read-next | 31.69 | 147.0 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | read-ready | 30.78 | 147.1 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | v47 | 13.94 | 65.7 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | DuckDB | 35.79 | 152.5 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | read-next | 13.73 | 64.4 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | read-ready | 14.49 | 63.2 | 0.00 | 0 | 0/24 |
| Q5 distinct users | v47 | 123.05 | 843.9 | 0.00 | 0 | 1/24 |
| Q5 distinct users | DuckDB | 365.87 | 2790.2 | 0.00 | 0 | 0/24 |
| Q5 distinct users | read-next | 125.09 | 850.2 | 0.00 | 0 | 0/24 |
| Q5 distinct users | read-ready | 125.94 | 857.7 | 0.00 | 0 | 1/24 |
| Q6 distinct phrases | v47 | 353.57 | 2596.6 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | DuckDB | 527.95 | 3991.1 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | read-next | 314.88 | 2257.2 | 0.00 | 0 | 1/24 |
| Q6 distinct phrases | read-ready | 289.95 | 2121.4 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | v47 | 289.15 | 2080.1 | 0.00 | 0 | 1/24 |
| Q13 phrase ranking | DuckDB | 471.28 | 3619.3 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | read-next | 277.60 | 2015.9 | 0.00 | 0 | 3/24 |
| Q13 phrase ranking | read-ready | 303.70 | 2210.4 | 0.00 | 0 | 3/24 |
| Q21 URL contains | v47 | 408.69 | 3205.0 | 0.00 | 0 | 0/24 |
| Q21 URL contains | DuckDB | 1302.81 | 10189.2 | 0.00 | 0 | 2/24 |
| Q21 URL contains | read-next | 383.00 | 2998.2 | 0.00 | 0 | 1/24 |
| Q21 URL contains | read-ready | 373.77 | 2931.2 | 0.00 | 0 | 0/24 |
| report-Q9-100 | v47 | 217.83 | 1471.1 | 0.00 | 0 | 6/24 |
| report-Q9-100 | DuckDB | 425.38 | 3262.0 | 0.00 | 0 | 0/24 |
| report-Q9-100 | read-next | 214.98 | 1454.2 | 0.00 | 0 | 5/24 |
| report-Q9-100 | read-ready | 225.79 | 1501.1 | 0.00 | 0 | 4/24 |
| report-Q14-100 | v47 | 406.56 | 2942.8 | 0.00 | 0 | 0/24 |
| report-Q14-100 | DuckDB | 1022.78 | 7915.8 | 0.10 | 0 | 13/24 |
| report-Q14-100 | read-next | 421.68 | 3003.1 | 0.00 | 0 | 0/24 |
| report-Q14-100 | read-ready | 416.54 | 3006.8 | 0.00 | 0 | 1/24 |
| report-Q15-100 | v47 | 382.82 | 2770.2 | 0.00 | 0 | 5/24 |
| report-Q15-100 | DuckDB | 592.06 | 4574.5 | 0.00 | 0 | 0/24 |
| report-Q15-100 | read-next | 396.71 | 2909.7 | 0.00 | 0 | 4/24 |
| report-Q15-100 | read-ready | 383.85 | 2805.0 | 0.00 | 0 | 4/24 |

[read48-a](read48-a-stats.csv) · [read48-b](read48-b-stats.csv)
