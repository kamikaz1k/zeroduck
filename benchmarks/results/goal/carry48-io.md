### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q9-100 | v47 | 213.91 | 1402.9 | 0.00 | 0 | 0/24 |
| report-Q9-100 | DuckDB | 421.41 | 3217.9 | 0.00 | 0 | 0/24 |
| report-Q9-100 | carry-hash | 220.53 | 1455.4 | 0.00 | 0 | 1/24 |
| report-Q9-100 | carry-plain | 223.69 | 1513.3 | 0.00 | 0 | 1/24 |
| report-Q11-100 | v47 | 50.50 | 355.1 | 0.00 | 0 | 0/24 |
| report-Q11-100 | DuckDB | 118.30 | 861.2 | 0.00 | 0 | 0/24 |
| report-Q11-100 | carry-hash | 50.23 | 352.0 | 0.00 | 0 | 0/24 |
| report-Q11-100 | carry-plain | 49.93 | 352.0 | 0.00 | 0 | 0/24 |
| report-Q14-100 | v47 | 395.91 | 2799.0 | 0.00 | 0 | 4/24 |
| report-Q14-100 | DuckDB | 878.71 | 6822.8 | 2.55 | 0 | 15/24 |
| report-Q14-100 | carry-hash | 408.64 | 2945.7 | 0.00 | 0 | 3/24 |
| report-Q14-100 | carry-plain | 400.23 | 2872.8 | 0.00 | 0 | 4/24 |
| report-Q9-8 | v47 | 26.61 | 134.2 | 0.00 | 0 | 0/24 |
| report-Q9-8 | DuckDB | 33.34 | 203.4 | 0.00 | 0 | 0/24 |
| report-Q9-8 | carry-hash | 26.81 | 133.8 | 0.00 | 0 | 0/24 |
| report-Q9-8 | carry-plain | 26.78 | 135.3 | 0.00 | 0 | 0/24 |
| report-Q11-8 | v47 | 9.54 | 45.6 | 0.00 | 0 | 0/24 |
| report-Q11-8 | DuckDB | 13.63 | 69.0 | 0.00 | 0 | 0/24 |
| report-Q11-8 | carry-hash | 9.46 | 44.9 | 0.00 | 0 | 0/24 |
| report-Q11-8 | carry-plain | 9.61 | 45.8 | 0.00 | 0 | 0/24 |
| report-Q14-8 | v47 | 44.28 | 226.2 | 0.00 | 0 | 0/24 |
| report-Q14-8 | DuckDB | 77.55 | 520.3 | 0.00 | 0 | 1/24 |
| report-Q14-8 | carry-hash | 44.91 | 233.3 | 0.00 | 0 | 0/24 |
| report-Q14-8 | carry-plain | 46.10 | 240.4 | 0.00 | 0 | 0/24 |
| pairs-runs | v47 | 7.44 | 41.4 | 0.00 | 0 | 0/24 |
| pairs-runs | DuckDB | 16.10 | 106.2 | 0.00 | 0 | 0/24 |
| pairs-runs | carry-hash | 7.42 | 42.5 | 0.00 | 0 | 0/24 |
| pairs-runs | carry-plain | 7.41 | 42.8 | 0.00 | 0 | 0/24 |
| pairs-shuffled | v47 | 21.17 | 124.3 | 0.00 | 0 | 0/24 |
| pairs-shuffled | DuckDB | 29.25 | 206.3 | 0.00 | 0 | 0/24 |
| pairs-shuffled | carry-hash | 21.13 | 121.8 | 0.00 | 0 | 0/24 |
| pairs-shuffled | carry-plain | 21.76 | 128.6 | 0.00 | 0 | 0/24 |
| pairs-taxi | v47 | 167.83 | 1086.9 | 0.00 | 0 | 0/24 |
| pairs-taxi | DuckDB | 98.25 | 749.3 | 0.00 | 0 | 0/24 |
| pairs-taxi | carry-hash | 175.72 | 1107.5 | 0.00 | 0 | 0/24 |
| pairs-taxi | carry-plain | 178.12 | 1128.8 | 0.00 | 0 | 0/24 |
| pairs-quantity | v47 | 551.18 | 4056.6 | 0.00 | 0 | 0/24 |
| pairs-quantity | DuckDB | 486.25 | 3817.9 | 0.00 | 0 | 0/24 |
| pairs-quantity | carry-hash | 560.04 | 4121.9 | 0.00 | 0 | 0/24 |
| pairs-quantity | carry-plain | 572.38 | 4233.2 | 0.00 | 0 | 0/24 |
| pairs-regions | v47 | 21.84 | 100.4 | 0.00 | 0 | 0/24 |
| pairs-regions | DuckDB | 17.61 | 114.9 | 0.00 | 0 | 0/24 |
| pairs-regions | carry-hash | 22.09 | 102.3 | 0.00 | 0 | 0/24 |
| pairs-regions | carry-plain | 21.92 | 102.9 | 0.00 | 0 | 0/24 |
| pairs-engine | v47 | 21.51 | 119.2 | 0.00 | 0 | 0/24 |
| pairs-engine | DuckDB | 39.04 | 246.0 | 0.00 | 0 | 0/24 |
| pairs-engine | carry-hash | 21.24 | 118.7 | 0.00 | 0 | 0/24 |
| pairs-engine | carry-plain | 22.34 | 123.7 | 0.00 | 0 | 0/24 |
| pairs-counter | v47 | 16.74 | 87.2 | 0.00 | 0 | 0/24 |
| pairs-counter | DuckDB | 34.39 | 209.8 | 0.00 | 0 | 0/24 |
| pairs-counter | carry-hash | 17.03 | 92.3 | 0.00 | 0 | 0/24 |
| pairs-counter | carry-plain | 17.87 | 96.1 | 0.00 | 0 | 0/24 |
| pairs-refresh | v47 | 24.65 | 139.0 | 0.00 | 0 | 0/24 |
| pairs-refresh | DuckDB | 33.58 | 210.2 | 0.00 | 0 | 0/24 |
| pairs-refresh | carry-hash | 25.07 | 141.9 | 0.00 | 0 | 0/24 |
| pairs-refresh | carry-plain | 26.23 | 144.3 | 0.00 | 0 | 0/24 |
| distinct-wide | v47 | 8.89 | 51.4 | 0.00 | 0 | 0/24 |
| distinct-wide | DuckDB | 17.52 | 112.9 | 0.00 | 0 | 3/24 |
| distinct-wide | carry-hash | 11.07 | 63.6 | 0.00 | 0 | 0/24 |
| distinct-wide | carry-plain | 10.48 | 58.6 | 0.00 | 0 | 0/24 |
| distinct-sparse | v47 | 5.76 | 32.3 | 0.00 | 0 | 0/24 |
| distinct-sparse | DuckDB | 6.09 | 31.0 | 0.00 | 0 | 2/24 |
| distinct-sparse | carry-hash | 5.79 | 32.4 | 0.00 | 0 | 0/24 |
| distinct-sparse | carry-plain | 5.52 | 32.3 | 0.00 | 0 | 0/24 |
| distinct-hot | v47 | 9.09 | 52.4 | 0.00 | 0 | 0/24 |
| distinct-hot | DuckDB | 17.98 | 110.5 | 0.00 | 0 | 4/24 |
| distinct-hot | carry-hash | 9.09 | 53.0 | 0.00 | 0 | 0/24 |
| distinct-hot | carry-plain | 9.59 | 56.0 | 0.00 | 0 | 0/24 |
| users8 | v47 | 10.07 | 54.4 | 0.00 | 0 | 0/24 |
| users8 | DuckDB | 25.02 | 152.6 | 0.00 | 0 | 0/24 |
| users8 | carry-hash | 10.06 | 53.7 | 0.00 | 0 | 0/24 |
| users8 | carry-plain | 10.03 | 54.3 | 0.00 | 0 | 0/24 |
| distinct-one | v47 | 22.97 | 144.8 | 0.00 | 0 | 0/24 |
| distinct-one | DuckDB | 27.21 | 185.7 | 0.00 | 0 | 6/24 |
| distinct-one | carry-hash | 22.46 | 145.3 | 0.00 | 0 | 0/24 |
| distinct-one | carry-plain | 22.91 | 145.7 | 0.00 | 0 | 0/24 |
| report-Q15-8 | v47 | 48.13 | 243.8 | 0.00 | 0 | 0/24 |
| report-Q15-8 | DuckDB | 57.67 | 373.3 | 0.00 | 0 | 0/24 |
| report-Q15-8 | carry-hash | 48.20 | 246.0 | 0.00 | 0 | 0/24 |
| report-Q15-8 | carry-plain | 47.98 | 245.7 | 0.00 | 0 | 0/24 |

[carry48-a](carry48-a-stats.csv) · [carry48-b](carry48-b-stats.csv)
