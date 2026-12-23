### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q9-100 | v47 | 234.96 | 1563.0 | 0.00 | 0 | 0/12 |
| report-Q9-100 | DuckDB | 444.71 | 3432.5 | 0.00 | 0 | 0/12 |
| report-Q9-100 | carry-hash | 239.21 | 1598.4 | 0.00 | 0 | 1/12 |
| report-Q9-100 | carry-plain | 259.45 | 1756.4 | 0.00 | 0 | 1/12 |
| report-Q11-100 | v47 | 53.77 | 382.5 | 0.00 | 0 | 0/12 |
| report-Q11-100 | DuckDB | 131.42 | 973.7 | 0.00 | 0 | 0/12 |
| report-Q11-100 | carry-hash | 54.27 | 388.9 | 0.00 | 0 | 0/12 |
| report-Q11-100 | carry-plain | 53.49 | 372.3 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v47 | 399.61 | 2872.6 | 0.00 | 0 | 1/12 |
| report-Q14-100 | DuckDB | 860.95 | 6602.8 | 0.00 | 0 | 5/12 |
| report-Q14-100 | carry-hash | 394.14 | 2855.2 | 0.00 | 0 | 0/12 |
| report-Q14-100 | carry-plain | 403.26 | 2887.3 | 0.00 | 0 | 1/12 |
| report-Q9-8 | v47 | 30.22 | 147.0 | 0.00 | 0 | 0/12 |
| report-Q9-8 | DuckDB | 34.99 | 210.5 | 0.00 | 0 | 0/12 |
| report-Q9-8 | carry-hash | 29.48 | 144.3 | 0.00 | 0 | 0/12 |
| report-Q9-8 | carry-plain | 28.22 | 141.3 | 0.00 | 0 | 0/12 |
| report-Q11-8 | v47 | 9.68 | 47.1 | 0.00 | 0 | 0/12 |
| report-Q11-8 | DuckDB | 13.79 | 69.2 | 0.00 | 0 | 0/12 |
| report-Q11-8 | carry-hash | 9.76 | 44.9 | 0.00 | 0 | 0/12 |
| report-Q11-8 | carry-plain | 9.95 | 47.1 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v47 | 42.95 | 225.4 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 77.55 | 520.3 | 0.00 | 0 | 0/12 |
| report-Q14-8 | carry-hash | 44.54 | 233.2 | 0.00 | 0 | 0/12 |
| report-Q14-8 | carry-plain | 45.21 | 232.1 | 0.00 | 0 | 0/12 |
| pairs-runs | v47 | 7.71 | 45.7 | 0.00 | 0 | 0/12 |
| pairs-runs | DuckDB | 17.67 | 117.4 | 0.00 | 0 | 0/12 |
| pairs-runs | carry-hash | 8.06 | 45.1 | 0.00 | 0 | 0/12 |
| pairs-runs | carry-plain | 8.16 | 47.6 | 0.00 | 0 | 0/12 |
| pairs-shuffled | v47 | 21.06 | 125.4 | 0.00 | 0 | 0/12 |
| pairs-shuffled | DuckDB | 29.92 | 209.0 | 0.00 | 0 | 0/12 |
| pairs-shuffled | carry-hash | 21.00 | 120.9 | 0.00 | 0 | 0/12 |
| pairs-shuffled | carry-plain | 22.46 | 129.0 | 0.00 | 0 | 0/12 |
| pairs-taxi | v47 | 175.72 | 1132.3 | 0.00 | 0 | 0/12 |
| pairs-taxi | DuckDB | 100.83 | 759.1 | 0.00 | 0 | 0/12 |
| pairs-taxi | carry-hash | 180.02 | 1159.9 | 0.00 | 0 | 0/12 |
| pairs-taxi | carry-plain | 175.47 | 1138.7 | 0.00 | 0 | 0/12 |
| pairs-quantity | v47 | 538.68 | 3976.5 | 0.00 | 0 | 0/12 |
| pairs-quantity | DuckDB | 486.25 | 3817.9 | 0.00 | 0 | 0/12 |
| pairs-quantity | carry-hash | 560.04 | 4121.9 | 0.00 | 0 | 0/12 |
| pairs-quantity | carry-plain | 561.41 | 4165.1 | 0.00 | 0 | 0/12 |
| pairs-regions | v47 | 20.80 | 98.9 | 0.00 | 0 | 0/12 |
| pairs-regions | DuckDB | 16.30 | 108.4 | 0.00 | 0 | 0/12 |
| pairs-regions | carry-hash | 21.43 | 99.8 | 0.00 | 0 | 0/12 |
| pairs-regions | carry-plain | 21.30 | 101.0 | 0.00 | 0 | 0/12 |
| pairs-engine | v47 | 21.38 | 118.7 | 0.00 | 0 | 0/12 |
| pairs-engine | DuckDB | 37.73 | 240.3 | 0.00 | 0 | 0/12 |
| pairs-engine | carry-hash | 21.46 | 118.0 | 0.00 | 0 | 0/12 |
| pairs-engine | carry-plain | 21.39 | 120.2 | 0.00 | 0 | 0/12 |
| pairs-counter | v47 | 16.01 | 84.9 | 0.00 | 0 | 0/12 |
| pairs-counter | DuckDB | 31.12 | 199.5 | 0.00 | 0 | 0/12 |
| pairs-counter | carry-hash | 16.18 | 88.4 | 0.00 | 0 | 0/12 |
| pairs-counter | carry-plain | 17.30 | 90.4 | 0.00 | 0 | 0/12 |
| pairs-refresh | v47 | 24.55 | 139.0 | 0.00 | 0 | 0/12 |
| pairs-refresh | DuckDB | 33.19 | 210.2 | 0.00 | 0 | 0/12 |
| pairs-refresh | carry-hash | 25.30 | 142.7 | 0.00 | 0 | 0/12 |
| pairs-refresh | carry-plain | 26.49 | 146.8 | 0.00 | 0 | 0/12 |
| distinct-wide | v47 | 8.89 | 51.0 | 0.00 | 0 | 0/12 |
| distinct-wide | DuckDB | 17.52 | 110.8 | 0.00 | 0 | 2/12 |
| distinct-wide | carry-hash | 12.04 | 65.9 | 0.00 | 0 | 0/12 |
| distinct-wide | carry-plain | 11.74 | 72.3 | 0.00 | 0 | 0/12 |
| distinct-sparse | v47 | 5.76 | 32.3 | 0.00 | 0 | 0/12 |
| distinct-sparse | DuckDB | 6.20 | 30.9 | 0.00 | 0 | 2/12 |
| distinct-sparse | carry-hash | 5.66 | 32.4 | 0.00 | 0 | 0/12 |
| distinct-sparse | carry-plain | 5.56 | 32.4 | 0.00 | 0 | 0/12 |
| distinct-hot | v47 | 9.88 | 56.8 | 0.00 | 0 | 0/12 |
| distinct-hot | DuckDB | 20.67 | 123.2 | 0.00 | 0 | 4/12 |
| distinct-hot | carry-hash | 10.18 | 58.8 | 0.00 | 0 | 0/12 |
| distinct-hot | carry-plain | 10.51 | 60.0 | 0.00 | 0 | 0/12 |
| users8 | v47 | 9.97 | 54.8 | 0.00 | 0 | 0/12 |
| users8 | DuckDB | 25.56 | 153.1 | 0.00 | 0 | 0/12 |
| users8 | carry-hash | 10.84 | 55.5 | 0.00 | 0 | 0/12 |
| users8 | carry-plain | 10.37 | 57.4 | 0.00 | 0 | 0/12 |
| distinct-one | v47 | 22.91 | 145.4 | 0.00 | 0 | 0/12 |
| distinct-one | DuckDB | 26.45 | 183.2 | 0.00 | 0 | 4/12 |
| distinct-one | carry-hash | 22.40 | 145.1 | 0.00 | 0 | 0/12 |
| distinct-one | carry-plain | 22.59 | 145.2 | 0.00 | 0 | 0/12 |
| report-Q15-8 | v47 | 47.76 | 251.0 | 0.00 | 0 | 0/12 |
| report-Q15-8 | DuckDB | 57.55 | 377.5 | 0.00 | 0 | 0/12 |
| report-Q15-8 | carry-hash | 48.59 | 246.0 | 0.00 | 0 | 0/12 |
| report-Q15-8 | carry-plain | 48.19 | 248.6 | 0.00 | 0 | 0/12 |

[carry48-a](carry48-a-stats.csv)
