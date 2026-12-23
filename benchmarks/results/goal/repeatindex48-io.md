### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q9-100 | v47 | 270.04 | 1832.7 | 0.00 | 0 | 0/24 |
| report-Q9-100 | DuckDB | 525.01 | 4064.7 | 0.00 | 0 | 0/24 |
| report-Q9-100 | reduce-index | 231.58 | 1591.7 | 0.00 | 0 | 0/24 |
| report-Q9-100 | reduce-offset | 232.71 | 1592.6 | 0.00 | 0 | 0/24 |
| report-Q11-100 | v47 | 62.84 | 427.1 | 0.00 | 0 | 1/24 |
| report-Q11-100 | DuckDB | 164.63 | 1187.8 | 0.00 | 0 | 1/24 |
| report-Q11-100 | reduce-index | 55.54 | 395.9 | 0.00 | 0 | 0/24 |
| report-Q11-100 | reduce-offset | 61.96 | 440.4 | 0.00 | 0 | 0/24 |
| report-Q14-100 | v47 | 438.10 | 3178.9 | 0.00 | 0 | 5/24 |
| report-Q14-100 | DuckDB | 970.23 | 7537.1 | 3.81 | 0 | 19/24 |
| report-Q14-100 | reduce-index | 423.91 | 3052.2 | 0.00 | 0 | 4/24 |
| report-Q14-100 | reduce-offset | 441.78 | 3232.7 | 0.00 | 0 | 5/24 |
| report-Q9-8 | v47 | 30.49 | 153.4 | 0.00 | 0 | 0/24 |
| report-Q9-8 | DuckDB | 41.06 | 250.1 | 0.00 | 0 | 0/24 |
| report-Q9-8 | reduce-index | 28.45 | 142.3 | 0.00 | 0 | 0/24 |
| report-Q9-8 | reduce-offset | 27.72 | 144.6 | 0.00 | 0 | 0/24 |
| report-Q11-8 | v47 | 10.48 | 48.2 | 0.00 | 0 | 0/24 |
| report-Q11-8 | DuckDB | 13.92 | 70.2 | 0.00 | 0 | 0/24 |
| report-Q11-8 | reduce-index | 9.96 | 47.7 | 0.00 | 0 | 0/24 |
| report-Q11-8 | reduce-offset | 10.09 | 48.6 | 0.00 | 0 | 0/24 |
| report-Q14-8 | v47 | 47.86 | 254.2 | 0.00 | 0 | 0/24 |
| report-Q14-8 | DuckDB | 86.76 | 564.4 | 0.00 | 0 | 0/24 |
| report-Q14-8 | reduce-index | 48.63 | 258.7 | 0.00 | 0 | 0/24 |
| report-Q14-8 | reduce-offset | 48.41 | 254.3 | 0.00 | 0 | 0/24 |
| pairs-runs | v47 | 7.47 | 41.6 | 0.00 | 0 | 0/24 |
| pairs-runs | DuckDB | 16.44 | 105.3 | 0.00 | 0 | 0/24 |
| pairs-runs | reduce-index | 7.06 | 40.1 | 0.00 | 0 | 0/24 |
| pairs-runs | reduce-offset | 7.14 | 40.4 | 0.00 | 0 | 0/24 |
| pairs-shuffled | v47 | 22.34 | 130.6 | 0.00 | 0 | 0/24 |
| pairs-shuffled | DuckDB | 29.81 | 211.1 | 0.00 | 0 | 0/24 |
| pairs-shuffled | reduce-index | 20.08 | 118.3 | 0.00 | 0 | 0/24 |
| pairs-shuffled | reduce-offset | 20.41 | 118.5 | 0.00 | 0 | 0/24 |
| pairs-taxi | v47 | 183.66 | 1167.7 | 0.00 | 0 | 0/24 |
| pairs-taxi | DuckDB | 106.81 | 814.2 | 0.00 | 0 | 0/24 |
| pairs-taxi | reduce-index | 201.28 | 1324.6 | 0.00 | 0 | 0/24 |
| pairs-taxi | reduce-offset | 191.29 | 1231.9 | 0.00 | 0 | 0/24 |
| pairs-quantity | v47 | 580.99 | 4285.9 | 0.00 | 0 | 0/24 |
| pairs-quantity | DuckDB | 539.73 | 4220.9 | 0.00 | 0 | 0/24 |
| pairs-quantity | reduce-index | 620.48 | 4597.2 | 0.00 | 0 | 0/24 |
| pairs-quantity | reduce-offset | 564.57 | 4147.4 | 0.00 | 0 | 0/24 |
| pairs-regions | v47 | 21.76 | 102.4 | 0.00 | 0 | 0/24 |
| pairs-regions | DuckDB | 17.29 | 113.5 | 0.00 | 0 | 0/24 |
| pairs-regions | reduce-index | 20.47 | 98.7 | 0.00 | 0 | 0/24 |
| pairs-regions | reduce-offset | 21.09 | 102.9 | 0.00 | 0 | 0/24 |
| pairs-engine | v47 | 21.46 | 122.9 | 0.00 | 0 | 0/24 |
| pairs-engine | DuckDB | 39.35 | 241.2 | 0.00 | 0 | 0/24 |
| pairs-engine | reduce-index | 20.03 | 115.1 | 0.00 | 0 | 0/24 |
| pairs-engine | reduce-offset | 21.00 | 118.1 | 0.00 | 0 | 0/24 |
| pairs-counter | v47 | 15.68 | 83.7 | 0.00 | 0 | 0/24 |
| pairs-counter | DuckDB | 31.22 | 193.1 | 0.00 | 0 | 0/24 |
| pairs-counter | reduce-index | 15.45 | 82.9 | 0.00 | 0 | 0/24 |
| pairs-counter | reduce-offset | 15.70 | 83.2 | 0.00 | 0 | 0/24 |
| pairs-refresh | v47 | 26.69 | 145.2 | 0.00 | 0 | 0/24 |
| pairs-refresh | DuckDB | 37.60 | 221.9 | 0.00 | 0 | 0/24 |
| pairs-refresh | reduce-index | 25.75 | 143.1 | 0.00 | 0 | 0/24 |
| pairs-refresh | reduce-offset | 24.90 | 141.0 | 0.00 | 0 | 0/24 |
| distinct-wide | v47 | 12.18 | 75.3 | 0.00 | 0 | 0/24 |
| distinct-wide | DuckDB | 19.53 | 121.8 | 0.00 | 0 | 4/24 |
| distinct-wide | reduce-index | 11.06 | 68.2 | 0.00 | 0 | 0/24 |
| distinct-wide | reduce-offset | 11.99 | 76.2 | 0.00 | 0 | 0/24 |
| distinct-sparse | v47 | 6.66 | 35.8 | 0.00 | 0 | 0/24 |
| distinct-sparse | DuckDB | 6.68 | 33.7 | 0.00 | 0 | 4/24 |
| distinct-sparse | reduce-index | 6.45 | 37.7 | 0.00 | 0 | 0/24 |
| distinct-sparse | reduce-offset | 6.23 | 34.6 | 0.00 | 0 | 0/24 |
| distinct-hot | v47 | 10.18 | 59.4 | 0.00 | 0 | 0/24 |
| distinct-hot | DuckDB | 20.66 | 133.5 | 0.00 | 0 | 7/24 |
| distinct-hot | reduce-index | 9.90 | 58.9 | 0.00 | 0 | 0/24 |
| distinct-hot | reduce-offset | 10.70 | 63.3 | 0.00 | 0 | 0/24 |
| users8 | v47 | 9.69 | 53.1 | 0.00 | 0 | 0/24 |
| users8 | DuckDB | 24.74 | 149.5 | 0.00 | 0 | 0/24 |
| users8 | reduce-index | 9.96 | 51.4 | 0.00 | 0 | 0/24 |
| users8 | reduce-offset | 9.78 | 52.5 | 0.00 | 0 | 0/24 |
| distinct-one | v47 | 23.74 | 149.1 | 0.00 | 0 | 0/24 |
| distinct-one | DuckDB | 29.47 | 199.5 | 0.00 | 0 | 6/24 |
| distinct-one | reduce-index | 23.07 | 147.7 | 0.00 | 0 | 0/24 |
| distinct-one | reduce-offset | 23.81 | 149.7 | 0.00 | 0 | 0/24 |
| report-Q15-8 | v47 | 49.63 | 251.1 | 0.00 | 0 | 0/24 |
| report-Q15-8 | DuckDB | 59.31 | 384.2 | 0.00 | 0 | 0/24 |
| report-Q15-8 | reduce-index | 48.91 | 241.9 | 0.00 | 0 | 0/24 |
| report-Q15-8 | reduce-offset | 49.00 | 247.6 | 0.00 | 0 | 0/24 |

[repeatindex48-a](repeatindex48-a-stats.csv) · [repeatindex48-b](repeatindex48-b-stats.csv)
