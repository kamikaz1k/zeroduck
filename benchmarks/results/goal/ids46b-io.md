### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Hits regions | DuckDB | 8.76 | 52.3 | 0.00 | 0 | 0/12 |
| Hits regions | id-high | 3.97 | 27.6 | 0.00 | 0 | 0/12 |
| Hits regions | dict-direct | 3.94 | 27.3 | 0.00 | 0 | 0/12 |
| Hits regions | v45 | 3.97 | 27.9 | 0.00 | 0 | 0/12 |
| Q8 grouped count | DuckDB | 28.63 | 181.8 | 0.00 | 0 | 0/12 |
| Q8 grouped count | id-high | 3.14 | 19.6 | 0.00 | 0 | 0/12 |
| Q8 grouped count | dict-direct | 3.19 | 20.3 | 0.00 | 0 | 0/12 |
| Q8 grouped count | v45 | 3.40 | 20.4 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | DuckDB | 53.87 | 212.8 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | id-high | 25.85 | 116.7 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | dict-direct | 25.70 | 117.4 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | v45 | 25.77 | 116.8 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | DuckDB | 35.63 | 142.3 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | id-high | 13.56 | 60.4 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | dict-direct | 13.09 | 58.4 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v45 | 13.03 | 57.5 | 0.00 | 0 | 0/12 |
| Q5 distinct users | DuckDB | 300.09 | 2305.7 | 0.00 | 0 | 0/12 |
| Q5 distinct users | id-high | 100.36 | 685.2 | 0.00 | 0 | 0/12 |
| Q5 distinct users | dict-direct | 107.12 | 711.1 | 0.00 | 0 | 0/12 |
| Q5 distinct users | v45 | 108.59 | 752.4 | 0.00 | 0 | 0/12 |
| report-Q14-100 | DuckDB | 850.26 | 6485.0 | 0.00 | 0 | 5/12 |
| report-Q14-100 | id-high | 470.49 | 3231.1 | 0.00 | 0 | 0/12 |
| report-Q14-100 | dict-direct | 473.22 | 3195.9 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v45 | 486.12 | 3276.3 | 0.00 | 0 | 0/12 |
| distinct-sparse | DuckDB | 6.72 | 33.4 | 0.00 | 0 | 3/12 |
| distinct-sparse | id-high | 6.72 | 38.3 | 0.00 | 0 | 0/12 |
| distinct-sparse | dict-direct | 7.22 | 38.2 | 0.00 | 0 | 0/12 |
| distinct-sparse | v45 | 7.02 | 40.4 | 0.00 | 0 | 0/12 |
| distinct-wide | DuckDB | 18.15 | 107.9 | 0.00 | 0 | 3/12 |
| distinct-wide | id-high | 12.43 | 80.6 | 0.00 | 0 | 0/12 |
| distinct-wide | dict-direct | 13.62 | 85.6 | 0.00 | 0 | 0/12 |
| distinct-wide | v45 | 11.36 | 72.0 | 0.00 | 0 | 0/12 |
| distinct-hot | DuckDB | 18.07 | 112.5 | 0.01 | 0 | 6/12 |
| distinct-hot | id-high | 9.54 | 55.1 | 0.00 | 0 | 0/12 |
| distinct-hot | dict-direct | 9.62 | 55.6 | 0.00 | 0 | 0/12 |
| distinct-hot | v45 | 9.25 | 55.6 | 0.00 | 0 | 0/12 |
| distinct-one | DuckDB | 28.14 | 181.3 | 0.00 | 0 | 3/12 |
| distinct-one | id-high | 24.70 | 154.5 | 0.00 | 0 | 0/12 |
| distinct-one | dict-direct | 24.24 | 148.2 | 0.00 | 0 | 0/12 |
| distinct-one | v45 | 22.96 | 144.7 | 0.00 | 0 | 0/12 |
| pairs-runs | DuckDB | 15.83 | 102.7 | 0.00 | 0 | 0/12 |
| pairs-runs | id-high | 7.41 | 41.2 | 0.00 | 0 | 0/12 |
| pairs-runs | dict-direct | 7.32 | 40.4 | 0.00 | 0 | 0/12 |
| pairs-runs | v45 | 7.56 | 40.6 | 0.00 | 0 | 0/12 |
| pairs-shuffled | DuckDB | 27.85 | 196.2 | 0.00 | 0 | 0/12 |
| pairs-shuffled | id-high | 21.21 | 120.7 | 0.00 | 0 | 0/12 |
| pairs-shuffled | dict-direct | 21.49 | 122.2 | 0.00 | 0 | 0/12 |
| pairs-shuffled | v45 | 21.35 | 121.0 | 0.00 | 0 | 0/12 |
| report-Q15-8 | DuckDB | 57.06 | 366.4 | 0.00 | 0 | 0/12 |
| report-Q15-8 | id-high | 55.88 | 278.3 | 0.00 | 0 | 0/12 |
| report-Q15-8 | dict-direct | 55.42 | 278.4 | 0.00 | 0 | 0/12 |
| report-Q15-8 | v45 | 55.42 | 274.9 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 79.98 | 519.3 | 0.00 | 0 | 0/12 |
| report-Q14-8 | id-high | 57.86 | 287.3 | 0.00 | 0 | 0/12 |
| report-Q14-8 | dict-direct | 52.43 | 261.3 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v45 | 54.67 | 281.7 | 0.00 | 0 | 0/12 |
| report-Q9-8 | DuckDB | 34.69 | 207.5 | 0.00 | 0 | 0/12 |
| report-Q9-8 | id-high | 29.08 | 147.2 | 0.00 | 0 | 0/12 |
| report-Q9-8 | dict-direct | 27.76 | 143.9 | 0.00 | 0 | 0/12 |
| report-Q9-8 | v45 | 28.63 | 145.7 | 0.00 | 0 | 0/12 |
| report-Q11-8 | DuckDB | 12.83 | 67.2 | 0.00 | 0 | 0/12 |
| report-Q11-8 | id-high | 9.23 | 46.5 | 0.00 | 0 | 0/12 |
| report-Q11-8 | dict-direct | 9.06 | 43.1 | 0.00 | 0 | 0/12 |
| report-Q11-8 | v45 | 9.66 | 49.8 | 0.00 | 0 | 0/12 |
| report-Q9-100 | DuckDB | 452.85 | 3465.9 | 0.00 | 0 | 0/12 |
| report-Q9-100 | id-high | 249.02 | 1680.1 | 0.00 | 0 | 0/12 |
| report-Q9-100 | dict-direct | 241.57 | 1654.8 | 0.00 | 0 | 0/12 |
| report-Q9-100 | v45 | 246.21 | 1665.3 | 0.00 | 0 | 0/12 |
| report-Q11-100 | DuckDB | 115.71 | 877.7 | 0.00 | 0 | 0/12 |
| report-Q11-100 | id-high | 54.12 | 379.9 | 0.00 | 0 | 0/12 |
| report-Q11-100 | dict-direct | 52.87 | 382.9 | 0.00 | 0 | 0/12 |
| report-Q11-100 | v45 | 61.27 | 448.7 | 0.00 | 0 | 0/12 |

[ids46b](ids46b-stats.csv)
