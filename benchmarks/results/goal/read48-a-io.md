### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | v47 | 14.19 | 103.9 | 0.00 | 0 | 0/12 |
| NYC taxi | DuckDB | 42.37 | 312.9 | 0.00 | 0 | 0/12 |
| NYC taxi | read-next | 14.78 | 110.6 | 0.00 | 0 | 0/12 |
| NYC taxi | read-ready | 13.03 | 98.2 | 0.00 | 0 | 0/12 |
| SF10 lineitem | v47 | 53.93 | 423.4 | 0.00 | 0 | 0/12 |
| SF10 lineitem | DuckDB | 153.47 | 1169.2 | 0.00 | 0 | 0/12 |
| SF10 lineitem | read-next | 58.69 | 445.3 | 0.00 | 0 | 0/12 |
| SF10 lineitem | read-ready | 51.98 | 404.8 | 0.00 | 0 | 0/12 |
| Q2 count | v47 | 4.82 | 28.7 | 0.00 | 0 | 0/12 |
| Q2 count | DuckDB | 31.59 | 202.6 | 0.00 | 0 | 0/12 |
| Q2 count | read-next | 4.58 | 30.0 | 0.00 | 0 | 0/12 |
| Q2 count | read-ready | 4.56 | 31.9 | 0.00 | 0 | 0/12 |
| Q8 grouped count | v47 | 3.74 | 22.4 | 0.00 | 0 | 0/12 |
| Q8 grouped count | DuckDB | 32.71 | 203.0 | 0.00 | 0 | 0/12 |
| Q8 grouped count | read-next | 3.59 | 22.6 | 0.00 | 0 | 0/12 |
| Q8 grouped count | read-ready | 3.69 | 22.7 | 0.00 | 0 | 0/12 |
| URL nonempty | v47 | 10.49 | 39.4 | 0.00 | 0 | 0/12 |
| URL nonempty | DuckDB | 49.55 | 315.0 | 0.00 | 0 | 0/12 |
| URL nonempty | read-next | 10.47 | 38.0 | 0.00 | 0 | 0/12 |
| URL nonempty | read-ready | 10.47 | 44.0 | 0.00 | 0 | 0/12 |
| Title nonempty | v47 | 38.30 | 214.6 | 0.00 | 0 | 0/12 |
| Title nonempty | DuckDB | 83.13 | 527.2 | 0.00 | 0 | 0/12 |
| Title nonempty | read-next | 37.48 | 208.1 | 0.00 | 0 | 0/12 |
| Title nonempty | read-ready | 37.84 | 219.9 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | v47 | 30.41 | 158.2 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | DuckDB | 63.80 | 266.4 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | read-next | 34.38 | 153.2 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | read-ready | 32.72 | 154.2 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v47 | 13.62 | 62.8 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | DuckDB | 35.89 | 160.3 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | read-next | 13.54 | 63.1 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | read-ready | 14.35 | 62.4 | 0.00 | 0 | 0/12 |
| Q5 distinct users | v47 | 131.72 | 900.5 | 0.00 | 0 | 1/12 |
| Q5 distinct users | DuckDB | 381.41 | 2945.6 | 0.00 | 0 | 0/12 |
| Q5 distinct users | read-next | 127.20 | 875.6 | 0.00 | 0 | 0/12 |
| Q5 distinct users | read-ready | 133.43 | 914.1 | 0.00 | 0 | 1/12 |
| Q6 distinct phrases | v47 | 419.84 | 3029.7 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | DuckDB | 546.04 | 4108.2 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | read-next | 321.30 | 2302.5 | 0.00 | 0 | 1/12 |
| Q6 distinct phrases | read-ready | 330.79 | 2440.1 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | v47 | 276.29 | 1979.1 | 0.00 | 0 | 1/12 |
| Q13 phrase ranking | DuckDB | 495.11 | 3764.6 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | read-next | 286.23 | 2051.0 | 0.00 | 0 | 3/12 |
| Q13 phrase ranking | read-ready | 300.44 | 2161.8 | 0.00 | 0 | 3/12 |
| Q21 URL contains | v47 | 448.77 | 3525.6 | 0.00 | 0 | 0/12 |
| Q21 URL contains | DuckDB | 1632.64 | 12811.1 | 0.00 | 0 | 2/12 |
| Q21 URL contains | read-next | 434.45 | 3355.5 | 0.00 | 0 | 1/12 |
| Q21 URL contains | read-ready | 369.88 | 2898.6 | 0.00 | 0 | 0/12 |
| report-Q9-100 | v47 | 220.69 | 1489.3 | 0.00 | 0.5 | 6/12 |
| report-Q9-100 | DuckDB | 491.05 | 3730.2 | 0.00 | 0 | 0/12 |
| report-Q9-100 | read-next | 212.74 | 1434.1 | 0.00 | 0 | 5/12 |
| report-Q9-100 | read-ready | 255.40 | 1715.5 | 0.00 | 0 | 4/12 |
| report-Q14-100 | v47 | 417.87 | 3041.7 | 0.00 | 0 | 0/12 |
| report-Q14-100 | DuckDB | 999.63 | 7733.4 | 0.00 | 0 | 6/12 |
| report-Q14-100 | read-next | 444.22 | 3175.4 | 0.00 | 0 | 0/12 |
| report-Q14-100 | read-ready | 431.57 | 3128.1 | 0.00 | 0 | 1/12 |
| report-Q15-100 | v47 | 374.12 | 2719.0 | 0.00 | 0 | 0/12 |
| report-Q15-100 | DuckDB | 587.87 | 4545.0 | 0.00 | 0 | 0/12 |
| report-Q15-100 | read-next | 375.36 | 2735.2 | 0.00 | 0 | 0/12 |
| report-Q15-100 | read-ready | 374.49 | 2757.8 | 0.00 | 0 | 0/12 |

[read48-a](read48-a-stats.csv)
