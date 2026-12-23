### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q9-100 | v47 | 251.34 | 1670.4 | 0.00 | 0 | 0/12 |
| report-Q9-100 | DuckDB | 482.20 | 3762.5 | 0.00 | 0 | 0/12 |
| report-Q9-100 | reduce-index | 221.16 | 1477.4 | 0.00 | 0 | 0/12 |
| report-Q9-100 | reduce-offset | 219.45 | 1496.5 | 0.00 | 0 | 0/12 |
| report-Q11-100 | v47 | 64.57 | 437.2 | 0.00 | 0 | 0/12 |
| report-Q11-100 | DuckDB | 145.51 | 1077.3 | 0.00 | 0 | 0/12 |
| report-Q11-100 | reduce-index | 56.83 | 404.3 | 0.00 | 0 | 0/12 |
| report-Q11-100 | reduce-offset | 63.49 | 443.6 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v47 | 428.14 | 3100.4 | 0.00 | 0 | 1/12 |
| report-Q14-100 | DuckDB | 993.68 | 7680.2 | 1.35 | 0 | 8/12 |
| report-Q14-100 | reduce-index | 435.53 | 3147.0 | 0.00 | 0 | 1/12 |
| report-Q14-100 | reduce-offset | 441.78 | 3233.2 | 0.00 | 0 | 2/12 |
| report-Q9-8 | v47 | 38.01 | 190.6 | 0.00 | 0 | 0/12 |
| report-Q9-8 | DuckDB | 58.83 | 376.7 | 0.00 | 0 | 0/12 |
| report-Q9-8 | reduce-index | 39.92 | 208.2 | 0.00 | 0 | 0/12 |
| report-Q9-8 | reduce-offset | 36.92 | 186.7 | 0.00 | 0 | 0/12 |
| report-Q11-8 | v47 | 10.48 | 49.3 | 0.00 | 0 | 0/12 |
| report-Q11-8 | DuckDB | 14.04 | 70.5 | 0.00 | 0 | 0/12 |
| report-Q11-8 | reduce-index | 10.44 | 49.2 | 0.00 | 0 | 0/12 |
| report-Q11-8 | reduce-offset | 10.61 | 50.3 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v47 | 47.94 | 258.9 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 86.76 | 578.8 | 0.00 | 0 | 0/12 |
| report-Q14-8 | reduce-index | 47.45 | 256.4 | 0.00 | 0 | 0/12 |
| report-Q14-8 | reduce-offset | 47.93 | 238.2 | 0.00 | 0 | 0/12 |
| pairs-runs | v47 | 7.52 | 41.4 | 0.00 | 0 | 0/12 |
| pairs-runs | DuckDB | 16.59 | 105.2 | 0.00 | 0 | 0/12 |
| pairs-runs | reduce-index | 7.07 | 40.0 | 0.00 | 0 | 0/12 |
| pairs-runs | reduce-offset | 7.14 | 40.1 | 0.00 | 0 | 0/12 |
| pairs-shuffled | v47 | 21.69 | 127.9 | 0.00 | 0 | 0/12 |
| pairs-shuffled | DuckDB | 29.41 | 202.2 | 0.00 | 0 | 0/12 |
| pairs-shuffled | reduce-index | 19.67 | 118.3 | 0.00 | 0 | 0/12 |
| pairs-shuffled | reduce-offset | 19.95 | 115.9 | 0.00 | 0 | 0/12 |
| pairs-taxi | v47 | 206.22 | 1349.4 | 0.00 | 0 | 0/12 |
| pairs-taxi | DuckDB | 111.24 | 844.3 | 0.00 | 0 | 0/12 |
| pairs-taxi | reduce-index | 233.11 | 1511.1 | 0.00 | 0 | 0/12 |
| pairs-taxi | reduce-offset | 184.20 | 1175.8 | 0.00 | 0 | 0/12 |
| pairs-quantity | v47 | 560.57 | 4111.1 | 0.00 | 0 | 0/12 |
| pairs-quantity | DuckDB | 535.96 | 4179.1 | 0.00 | 0 | 0/12 |
| pairs-quantity | reduce-index | 646.05 | 4764.7 | 0.00 | 0 | 0/12 |
| pairs-quantity | reduce-offset | 575.76 | 4223.1 | 0.00 | 0 | 0/12 |
| pairs-regions | v47 | 22.37 | 104.2 | 0.00 | 0 | 0/12 |
| pairs-regions | DuckDB | 17.62 | 116.3 | 0.00 | 0 | 0/12 |
| pairs-regions | reduce-index | 20.94 | 100.6 | 0.00 | 0 | 0/12 |
| pairs-regions | reduce-offset | 22.07 | 108.0 | 0.00 | 0 | 0/12 |
| pairs-engine | v47 | 20.57 | 113.0 | 0.00 | 0 | 0/12 |
| pairs-engine | DuckDB | 37.61 | 228.7 | 0.00 | 0 | 0/12 |
| pairs-engine | reduce-index | 18.98 | 108.3 | 0.00 | 0 | 0/12 |
| pairs-engine | reduce-offset | 19.78 | 112.7 | 0.00 | 0 | 0/12 |
| pairs-counter | v47 | 15.57 | 83.5 | 0.00 | 0 | 0/12 |
| pairs-counter | DuckDB | 30.51 | 193.1 | 0.00 | 0 | 0/12 |
| pairs-counter | reduce-index | 15.39 | 82.2 | 0.00 | 0 | 0/12 |
| pairs-counter | reduce-offset | 15.50 | 82.3 | 0.00 | 0 | 0/12 |
| pairs-refresh | v47 | 25.40 | 142.1 | 0.00 | 0 | 0/12 |
| pairs-refresh | DuckDB | 36.22 | 212.3 | 0.00 | 0 | 0/12 |
| pairs-refresh | reduce-index | 23.62 | 134.6 | 0.00 | 0 | 0/12 |
| pairs-refresh | reduce-offset | 24.17 | 136.9 | 0.00 | 0 | 0/12 |
| distinct-wide | v47 | 12.77 | 79.5 | 0.00 | 0 | 0/12 |
| distinct-wide | DuckDB | 24.49 | 146.3 | 0.00 | 0 | 4/12 |
| distinct-wide | reduce-index | 11.57 | 72.6 | 0.00 | 0 | 0/12 |
| distinct-wide | reduce-offset | 11.42 | 73.0 | 0.00 | 0 | 0/12 |
| distinct-sparse | v47 | 7.80 | 44.6 | 0.00 | 0 | 0/12 |
| distinct-sparse | DuckDB | 9.29 | 46.5 | 0.00 | 0 | 3/12 |
| distinct-sparse | reduce-index | 7.41 | 44.6 | 0.00 | 0 | 0/12 |
| distinct-sparse | reduce-offset | 7.21 | 38.5 | 0.00 | 0 | 0/12 |
| distinct-hot | v47 | 9.61 | 54.5 | 0.00 | 0 | 0/12 |
| distinct-hot | DuckDB | 19.20 | 123.6 | 0.00 | 0 | 4/12 |
| distinct-hot | reduce-index | 8.84 | 53.5 | 0.00 | 0 | 0/12 |
| distinct-hot | reduce-offset | 9.61 | 59.4 | 0.00 | 0 | 0/12 |
| users8 | v47 | 9.63 | 53.1 | 0.00 | 0 | 0/12 |
| users8 | DuckDB | 25.01 | 149.5 | 0.00 | 0 | 0/12 |
| users8 | reduce-index | 9.91 | 51.1 | 0.00 | 0 | 0/12 |
| users8 | reduce-offset | 9.61 | 53.0 | 0.00 | 0 | 0/12 |
| distinct-one | v47 | 22.95 | 146.8 | 0.00 | 0 | 0/12 |
| distinct-one | DuckDB | 26.90 | 182.8 | 0.01 | 0 | 6/12 |
| distinct-one | reduce-index | 22.27 | 144.6 | 0.00 | 0 | 0/12 |
| distinct-one | reduce-offset | 23.03 | 147.1 | 0.00 | 0 | 0/12 |
| report-Q15-8 | v47 | 47.93 | 243.4 | 0.00 | 0 | 0/12 |
| report-Q15-8 | DuckDB | 57.90 | 381.2 | 0.00 | 0 | 0/12 |
| report-Q15-8 | reduce-index | 48.47 | 241.2 | 0.00 | 0 | 0/12 |
| report-Q15-8 | reduce-offset | 48.44 | 243.2 | 0.00 | 0 | 0/12 |

[repeatindex48-a](repeatindex48-a-stats.csv)
