### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q11-8 | DuckDB | 13.38 | 69.0 | 0.00 | 0 | 0/8 |
| report-Q11-8 | composite-offsets | 9.02 | 45.1 | 0.00 | 0 | 0/8 |
| report-Q11-8 | offsets-only | 9.39 | 46.5 | 0.00 | 0 | 0/8 |
| report-Q11-8 | tag-eight | 9.18 | 45.4 | 0.00 | 0 | 0/8 |
| report-Q14-8 | DuckDB | 77.46 | 522.9 | 0.00 | 0 | 0/8 |
| report-Q14-8 | composite-offsets | 48.87 | 252.1 | 0.00 | 0 | 0/8 |
| report-Q14-8 | offsets-only | 47.33 | 250.2 | 0.00 | 0 | 0/8 |
| report-Q14-8 | tag-eight | 51.33 | 265.4 | 0.00 | 0 | 0/8 |
| mix-long | DuckDB | 14.63 | 89.9 | 0.00 | 0 | 0/8 |
| mix-long | composite-offsets | 15.84 | 91.3 | 0.00 | 0 | 0/8 |
| mix-long | offsets-only | 16.74 | 95.8 | 0.00 | 0 | 0/8 |
| mix-long | tag-eight | 16.45 | 96.1 | 0.00 | 0 | 0/8 |
| mix-many | DuckDB | 11.22 | 65.4 | 0.00 | 0 | 0/8 |
| mix-many | composite-offsets | 16.66 | 100.4 | 0.00 | 0 | 0/8 |
| mix-many | offsets-only | 16.25 | 96.8 | 0.00 | 0 | 0/8 |
| mix-many | tag-eight | 16.54 | 98.4 | 0.00 | 0 | 0/8 |
| mix-both | DuckDB | 10.33 | 57.1 | 0.00 | 0 | 0/8 |
| mix-both | composite-offsets | 14.89 | 85.9 | 0.00 | 0 | 0/8 |
| mix-both | offsets-only | 14.96 | 86.0 | 0.00 | 0 | 0/8 |
| mix-both | tag-eight | 14.94 | 86.9 | 0.00 | 0 | 0/8 |
| mix-high | DuckDB | 11.54 | 64.0 | 0.00 | 0 | 0/8 |
| mix-high | composite-offsets | 15.21 | 89.7 | 0.00 | 0 | 0/8 |
| mix-high | offsets-only | 15.31 | 90.0 | 0.00 | 0 | 0/8 |
| mix-high | tag-eight | 15.04 | 90.1 | 0.00 | 0 | 0/8 |
| mix-low | DuckDB | 13.94 | 77.8 | 0.00 | 0 | 0/8 |
| mix-low | composite-offsets | 16.65 | 99.7 | 0.00 | 0 | 0/8 |
| mix-low | offsets-only | 25.25 | 158.8 | 0.00 | 0 | 0/8 |
| mix-low | tag-eight | 18.19 | 105.4 | 0.00 | 0 | 0/8 |
| mix-dense | DuckDB | 5.89 | 27.4 | 0.00 | 0 | 0/8 |
| mix-dense | composite-offsets | 10.69 | 71.4 | 0.00 | 0 | 0/8 |
| mix-dense | offsets-only | 11.37 | 72.7 | 0.00 | 0 | 0/8 |
| mix-dense | tag-eight | 10.97 | 71.1 | 0.00 | 0 | 0/8 |
| composite-hot | DuckDB | 9.43 | 50.4 | 0.00 | 0 | 0/8 |
| composite-hot | composite-offsets | 7.12 | 43.7 | 0.00 | 0 | 0/8 |
| composite-hot | offsets-only | 7.32 | 43.2 | 0.00 | 0 | 0/8 |
| composite-hot | tag-eight | 7.53 | 46.5 | 0.00 | 0 | 0/8 |
| composite-sparse | DuckDB | 5.97 | 29.1 | 0.00 | 0 | 0/8 |
| composite-sparse | composite-offsets | 5.65 | 32.4 | 0.00 | 0 | 0/8 |
| composite-sparse | offsets-only | 5.37 | 30.6 | 0.00 | 0 | 0/8 |
| composite-sparse | tag-eight | 5.37 | 30.7 | 0.00 | 0 | 0/8 |
| composite-one | DuckDB | 18.58 | 110.2 | 0.00 | 0 | 0/8 |
| composite-one | composite-offsets | 21.28 | 139.8 | 0.00 | 0 | 0/8 |
| composite-one | offsets-only | 19.60 | 130.7 | 0.00 | 0 | 0/8 |
| composite-one | tag-eight | 19.22 | 124.8 | 0.00 | 0 | 0/8 |
| composite-wide | DuckDB | 18.77 | 121.7 | 0.00 | 0 | 0/8 |
| composite-wide | composite-offsets | 32.15 | 187.4 | 0.00 | 0 | 0/8 |
| composite-wide | offsets-only | 32.81 | 190.4 | 0.00 | 0 | 0/8 |
| composite-wide | tag-eight | 28.70 | 169.4 | 0.00 | 0 | 0/8 |
| report-Q15-8 | DuckDB | 62.46 | 395.4 | 0.00 | 0 | 0/8 |
| report-Q15-8 | composite-offsets | 50.56 | 266.1 | 0.00 | 0 | 0/8 |
| report-Q15-8 | offsets-only | 49.09 | 272.5 | 0.00 | 0 | 0/8 |
| report-Q15-8 | tag-eight | 55.11 | 303.1 | 0.00 | 0 | 0/8 |
| report-Q15-100 | DuckDB | 555.44 | 4282.8 | 0.00 | 0 | 0/8 |
| report-Q15-100 | composite-offsets | 347.29 | 2583.2 | 0.00 | 0 | 0/8 |
| report-Q15-100 | offsets-only | 345.35 | 2589.6 | 0.00 | 0 | 0/8 |
| report-Q15-100 | tag-eight | 384.80 | 2873.3 | 0.00 | 0 | 0/8 |

[solo47-b](solo47-b-stats.csv)
