### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q9-100 | DuckDB | 439.62 | 3393.2 | 0.00 | 0 | 0/6 |
| report-Q9-100 | null-marker | 229.72 | 1578.2 | 0.00 | 0 | 0/6 |
| report-Q9-100 | composite-offsets | 233.13 | 1583.4 | 0.00 | 0 | 0/6 |
| report-Q11-100 | DuckDB | 111.46 | 825.3 | 0.00 | 0 | 0/6 |
| report-Q11-100 | null-marker | 50.73 | 340.1 | 0.00 | 0 | 0/6 |
| report-Q11-100 | composite-offsets | 53.12 | 380.1 | 0.00 | 0 | 0/6 |
| report-Q14-100 | DuckDB | 816.55 | 6255.5 | 0.66 | 0 | 3/6 |
| report-Q14-100 | null-marker | 378.62 | 2742.7 | 0.00 | 0 | 0/6 |
| report-Q14-100 | composite-offsets | 376.25 | 2734.7 | 0.00 | 0 | 0/6 |
| report-Q9-8 | DuckDB | 31.91 | 200.6 | 0.00 | 0 | 0/6 |
| report-Q9-8 | null-marker | 25.06 | 125.9 | 0.00 | 0 | 0/6 |
| report-Q9-8 | composite-offsets | 25.96 | 132.4 | 0.00 | 0 | 0/6 |
| report-Q11-8 | DuckDB | 13.47 | 71.2 | 0.00 | 0 | 0/6 |
| report-Q11-8 | null-marker | 9.77 | 45.2 | 0.00 | 0 | 0/6 |
| report-Q11-8 | composite-offsets | 9.33 | 46.1 | 0.00 | 0 | 0/6 |
| report-Q14-8 | DuckDB | 73.92 | 493.3 | 0.00 | 0 | 0/6 |
| report-Q14-8 | null-marker | 44.26 | 223.3 | 0.00 | 0 | 0/6 |
| report-Q14-8 | composite-offsets | 46.33 | 237.2 | 0.00 | 0 | 0/6 |
| pairs-runs | DuckDB | 15.02 | 101.9 | 0.00 | 0 | 0/6 |
| pairs-runs | null-marker | 7.38 | 41.2 | 0.00 | 0 | 0/6 |
| pairs-runs | composite-offsets | 7.15 | 40.0 | 0.00 | 0 | 0/6 |
| pairs-shuffled | DuckDB | 27.74 | 197.1 | 0.00 | 0 | 0/6 |
| pairs-shuffled | null-marker | 21.50 | 122.9 | 0.00 | 0 | 0/6 |
| pairs-shuffled | composite-offsets | 20.82 | 119.4 | 0.00 | 0 | 0/6 |
| pairs-taxi | DuckDB | 101.91 | 770.3 | 0.00 | 0 | 0/6 |
| pairs-taxi | null-marker | 210.18 | 1352.2 | 0.00 | 0 | 0/6 |
| pairs-taxi | composite-offsets | 186.84 | 1204.0 | 0.00 | 0 | 0/6 |
| pairs-quantity | DuckDB | 496.22 | 3886.1 | 0.00 | 0 | 0/6 |
| pairs-quantity | null-marker | 530.61 | 3845.6 | 0.00 | 0 | 0/6 |
| pairs-quantity | composite-offsets | 570.70 | 4179.7 | 0.00 | 0 | 0/6 |
| pairs-regions | DuckDB | 17.12 | 109.4 | 0.00 | 0 | 0/6 |
| pairs-regions | null-marker | 21.86 | 99.7 | 0.00 | 0 | 0/6 |
| pairs-regions | composite-offsets | 21.65 | 103.0 | 0.00 | 0 | 0/6 |
| pairs-engine | DuckDB | 41.79 | 259.0 | 0.00 | 0 | 0/6 |
| pairs-engine | null-marker | 23.38 | 132.1 | 0.00 | 0 | 0/6 |
| pairs-engine | composite-offsets | 22.57 | 126.8 | 0.00 | 0 | 0/6 |
| pairs-counter | DuckDB | 29.14 | 188.6 | 0.00 | 0 | 0/6 |
| pairs-counter | null-marker | 15.74 | 85.8 | 0.00 | 0 | 0/6 |
| pairs-counter | composite-offsets | 15.20 | 82.0 | 0.00 | 0 | 0/6 |
| pairs-refresh | DuckDB | 34.67 | 212.3 | 0.00 | 0 | 0/6 |
| pairs-refresh | null-marker | 24.64 | 136.5 | 0.00 | 0 | 0/6 |
| pairs-refresh | composite-offsets | 24.56 | 141.6 | 0.00 | 0 | 0/6 |
| distinct-wide | DuckDB | 18.06 | 110.8 | 0.00 | 0 | 0/6 |
| distinct-wide | null-marker | 11.74 | 71.9 | 0.00 | 0 | 0/6 |
| distinct-wide | composite-offsets | 8.44 | 48.0 | 0.00 | 0 | 0/6 |
| distinct-sparse | DuckDB | 7.36 | 35.9 | 0.00 | 0 | 0/6 |
| distinct-sparse | null-marker | 6.47 | 36.0 | 0.00 | 0 | 0/6 |
| distinct-sparse | composite-offsets | 6.46 | 37.2 | 0.00 | 0 | 0/6 |
| distinct-hot | DuckDB | 20.17 | 118.1 | 0.00 | 0 | 0/6 |
| distinct-hot | null-marker | 11.02 | 56.2 | 0.00 | 0 | 0/6 |
| distinct-hot | composite-offsets | 10.97 | 57.6 | 0.00 | 0 | 0/6 |
| users8 | DuckDB | 25.91 | 150.2 | 0.00 | 0 | 0/6 |
| users8 | null-marker | 10.03 | 54.0 | 0.00 | 0 | 0/6 |
| users8 | composite-offsets | 11.44 | 58.3 | 0.00 | 0 | 0/6 |
| report-Q15-100 | DuckDB | 554.14 | 4228.4 | 0.00 | 0 | 0/6 |
| report-Q15-100 | null-marker | 334.62 | 2489.6 | 0.00 | 0 | 0/6 |
| report-Q15-100 | composite-offsets | 330.34 | 2441.0 | 0.00 | 0 | 0/6 |
| composite-wide | DuckDB | 23.09 | 136.8 | 0.00 | 0 | 0/6 |
| composite-wide | null-marker | 34.22 | 194.8 | 0.00 | 0 | 0/6 |
| composite-wide | composite-offsets | 31.54 | 184.0 | 0.00 | 0 | 0/6 |
| mix-high | DuckDB | 12.95 | 66.4 | 0.00 | 0 | 0/6 |
| mix-high | null-marker | 17.52 | 100.2 | 0.00 | 0 | 0/6 |
| mix-high | composite-offsets | 17.22 | 100.5 | 0.00 | 0 | 0/6 |
| distinct-one | DuckDB | 26.27 | 176.7 | 0.00 | 0 | 0/6 |
| distinct-one | null-marker | 22.27 | 142.1 | 0.00 | 0 | 0/6 |
| distinct-one | composite-offsets | 22.42 | 145.2 | 0.00 | 0 | 0/6 |

[marker47-a](marker47-a-stats.csv)
