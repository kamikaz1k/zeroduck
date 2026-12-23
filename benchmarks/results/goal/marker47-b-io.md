### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| distinct-one | DuckDB | 27.41 | 192.0 | 0.00 | 0 | 0/6 |
| distinct-one | null-marker | 22.77 | 143.8 | 0.00 | 0 | 0/6 |
| distinct-one | composite-offsets | 22.77 | 146.8 | 0.00 | 0 | 0/6 |
| mix-high | DuckDB | 10.87 | 59.0 | 0.00 | 0 | 0/6 |
| mix-high | null-marker | 16.70 | 100.6 | 0.00 | 0 | 0/6 |
| mix-high | composite-offsets | 16.87 | 102.6 | 0.00 | 0 | 0/6 |
| composite-wide | DuckDB | 20.00 | 135.1 | 0.00 | 0 | 0/6 |
| composite-wide | null-marker | 31.61 | 198.8 | 0.00 | 0 | 0/6 |
| composite-wide | composite-offsets | 28.76 | 176.7 | 0.00 | 0 | 0/6 |
| report-Q15-100 | DuckDB | 565.32 | 4323.3 | 0.00 | 0 | 0/6 |
| report-Q15-100 | null-marker | 354.94 | 2612.0 | 0.00 | 0 | 0/6 |
| report-Q15-100 | composite-offsets | 350.98 | 2567.2 | 0.00 | 0 | 0/6 |
| users8 | DuckDB | 24.24 | 152.3 | 0.00 | 0 | 0/6 |
| users8 | null-marker | 9.16 | 49.6 | 0.00 | 0 | 0/6 |
| users8 | composite-offsets | 10.48 | 58.9 | 0.00 | 0 | 0/6 |
| distinct-hot | DuckDB | 16.18 | 109.2 | 0.00 | 0 | 0/6 |
| distinct-hot | null-marker | 8.98 | 50.8 | 0.00 | 0 | 0/6 |
| distinct-hot | composite-offsets | 8.98 | 53.0 | 0.00 | 0 | 0/6 |
| distinct-sparse | DuckDB | 6.17 | 31.9 | 0.00 | 0 | 0/6 |
| distinct-sparse | null-marker | 5.73 | 32.3 | 0.00 | 0 | 0/6 |
| distinct-sparse | composite-offsets | 5.84 | 33.0 | 0.00 | 0 | 0/6 |
| distinct-wide | DuckDB | 17.10 | 105.9 | 0.00 | 0 | 0/6 |
| distinct-wide | null-marker | 8.86 | 50.8 | 0.00 | 0 | 0/6 |
| distinct-wide | composite-offsets | 10.77 | 62.6 | 0.00 | 0 | 0/6 |
| pairs-refresh | DuckDB | 32.49 | 207.3 | 0.00 | 0 | 0/6 |
| pairs-refresh | null-marker | 24.04 | 135.3 | 0.00 | 0 | 0/6 |
| pairs-refresh | composite-offsets | 23.57 | 133.6 | 0.00 | 0 | 0/6 |
| pairs-counter | DuckDB | 34.16 | 215.1 | 0.00 | 0 | 1/6 |
| pairs-counter | null-marker | 16.74 | 90.7 | 0.00 | 0 | 0/6 |
| pairs-counter | composite-offsets | 17.34 | 94.2 | 0.00 | 0 | 0/6 |
| pairs-engine | DuckDB | 34.53 | 225.0 | 0.00 | 0 | 0/6 |
| pairs-engine | null-marker | 19.45 | 113.3 | 0.00 | 0 | 0/6 |
| pairs-engine | composite-offsets | 21.41 | 117.2 | 0.00 | 0 | 0/6 |
| pairs-regions | DuckDB | 16.23 | 108.2 | 0.00 | 0 | 0/6 |
| pairs-regions | null-marker | 21.34 | 99.8 | 0.00 | 0 | 0/6 |
| pairs-regions | composite-offsets | 21.29 | 97.5 | 0.00 | 0 | 0/6 |
| pairs-quantity | DuckDB | 513.35 | 4034.1 | 0.00 | 0 | 0/6 |
| pairs-quantity | null-marker | 575.42 | 4262.9 | 0.00 | 0 | 0/6 |
| pairs-quantity | composite-offsets | 571.67 | 4181.6 | 0.00 | 0 | 0/6 |
| pairs-taxi | DuckDB | 90.01 | 689.3 | 0.00 | 0 | 0/6 |
| pairs-taxi | null-marker | 161.48 | 1016.2 | 0.00 | 0 | 0/6 |
| pairs-taxi | composite-offsets | 159.81 | 985.3 | 0.00 | 0 | 0/6 |
| pairs-shuffled | DuckDB | 27.15 | 193.1 | 0.00 | 0 | 0/6 |
| pairs-shuffled | null-marker | 21.21 | 123.5 | 0.00 | 0 | 0/6 |
| pairs-shuffled | composite-offsets | 21.01 | 124.6 | 0.00 | 0 | 0/6 |
| pairs-runs | DuckDB | 15.48 | 102.5 | 0.00 | 0 | 0/6 |
| pairs-runs | null-marker | 7.15 | 40.2 | 0.00 | 0 | 0/6 |
| pairs-runs | composite-offsets | 7.30 | 40.2 | 0.00 | 0 | 0/6 |
| report-Q14-8 | DuckDB | 71.42 | 481.1 | 0.00 | 0 | 0/6 |
| report-Q14-8 | null-marker | 44.12 | 225.8 | 0.00 | 0 | 0/6 |
| report-Q14-8 | composite-offsets | 48.74 | 251.8 | 0.00 | 0 | 0/6 |
| report-Q11-8 | DuckDB | 13.06 | 67.9 | 0.00 | 0 | 0/6 |
| report-Q11-8 | null-marker | 8.56 | 43.8 | 0.00 | 0 | 0/6 |
| report-Q11-8 | composite-offsets | 8.76 | 44.8 | 0.00 | 0 | 0/6 |
| report-Q9-8 | DuckDB | 33.98 | 201.8 | 0.00 | 0 | 0/6 |
| report-Q9-8 | null-marker | 24.68 | 126.9 | 0.00 | 0 | 0/6 |
| report-Q9-8 | composite-offsets | 25.04 | 127.3 | 0.00 | 0 | 0/6 |
| report-Q14-100 | DuckDB | 864.52 | 6620.5 | 23.42 | 0 | 4/6 |
| report-Q14-100 | null-marker | 389.52 | 2806.7 | 0.00 | 0 | 0/6 |
| report-Q14-100 | composite-offsets | 411.95 | 3014.3 | 0.00 | 0 | 0/6 |
| report-Q11-100 | DuckDB | 112.16 | 848.7 | 0.00 | 0 | 0/6 |
| report-Q11-100 | null-marker | 61.59 | 438.4 | 0.00 | 0 | 0/6 |
| report-Q11-100 | composite-offsets | 57.04 | 401.1 | 0.00 | 0 | 0/6 |
| report-Q9-100 | DuckDB | 377.04 | 2910.0 | 0.00 | 0 | 0/6 |
| report-Q9-100 | null-marker | 202.86 | 1354.1 | 0.00 | 0 | 0/6 |
| report-Q9-100 | composite-offsets | 205.49 | 1360.9 | 0.00 | 0 | 0/6 |

[marker47-b](marker47-b-stats.csv)
