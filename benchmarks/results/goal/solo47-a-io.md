### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q15-100 | DuckDB | 591.47 | 4565.8 | 0.00 | 0 | 0/8 |
| report-Q15-100 | offsets-only | 380.87 | 2809.0 | 0.00 | 0 | 0/8 |
| report-Q15-100 | composite-offsets | 337.99 | 2505.7 | 0.00 | 0 | 0/8 |
| report-Q15-100 | tag-eight | 381.67 | 2803.8 | 0.00 | 0 | 0/8 |
| report-Q15-8 | DuckDB | 58.63 | 375.7 | 0.00 | 0 | 0/8 |
| report-Q15-8 | offsets-only | 48.34 | 250.4 | 0.00 | 0 | 0/8 |
| report-Q15-8 | composite-offsets | 47.66 | 242.0 | 0.00 | 0 | 0/8 |
| report-Q15-8 | tag-eight | 52.18 | 266.9 | 0.00 | 0 | 0/8 |
| composite-wide | DuckDB | 19.84 | 126.0 | 0.00 | 0 | 0/8 |
| composite-wide | offsets-only | 29.21 | 172.9 | 0.00 | 0 | 0/8 |
| composite-wide | composite-offsets | 26.22 | 156.6 | 0.00 | 0 | 0/8 |
| composite-wide | tag-eight | 30.06 | 174.5 | 0.00 | 0 | 0/8 |
| composite-one | DuckDB | 16.86 | 109.9 | 0.00 | 0 | 0/8 |
| composite-one | offsets-only | 18.61 | 119.7 | 0.00 | 0 | 0/8 |
| composite-one | composite-offsets | 17.85 | 118.9 | 0.00 | 0 | 0/8 |
| composite-one | tag-eight | 19.00 | 125.9 | 0.00 | 0 | 0/8 |
| composite-sparse | DuckDB | 6.95 | 32.6 | 0.00 | 0 | 0/8 |
| composite-sparse | offsets-only | 6.35 | 34.0 | 0.00 | 0 | 0/8 |
| composite-sparse | composite-offsets | 7.22 | 38.2 | 0.00 | 0 | 0/8 |
| composite-sparse | tag-eight | 6.35 | 35.4 | 0.00 | 0 | 0/8 |
| composite-hot | DuckDB | 8.38 | 43.2 | 0.00 | 0 | 0/8 |
| composite-hot | offsets-only | 7.23 | 47.2 | 0.00 | 0 | 0/8 |
| composite-hot | composite-offsets | 7.07 | 45.0 | 0.00 | 0 | 0/8 |
| composite-hot | tag-eight | 7.60 | 47.6 | 0.00 | 0 | 0/8 |
| mix-dense | DuckDB | 6.98 | 31.9 | 0.00 | 0 | 0/8 |
| mix-dense | offsets-only | 12.83 | 85.0 | 0.00 | 0 | 0/8 |
| mix-dense | composite-offsets | 13.48 | 86.6 | 0.00 | 0 | 0/8 |
| mix-dense | tag-eight | 11.50 | 75.9 | 0.00 | 0 | 0/8 |
| mix-low | DuckDB | 11.32 | 60.9 | 0.00 | 0 | 0/8 |
| mix-low | offsets-only | 17.28 | 104.6 | 0.00 | 0 | 0/8 |
| mix-low | composite-offsets | 16.07 | 95.3 | 0.00 | 0 | 0/8 |
| mix-low | tag-eight | 16.25 | 94.5 | 0.00 | 0 | 0/8 |
| mix-high | DuckDB | 10.17 | 59.3 | 0.00 | 0 | 0/8 |
| mix-high | offsets-only | 15.23 | 90.3 | 0.00 | 0 | 0/8 |
| mix-high | composite-offsets | 15.30 | 89.4 | 0.00 | 0 | 0/8 |
| mix-high | tag-eight | 15.12 | 90.4 | 0.00 | 0 | 0/8 |
| mix-both | DuckDB | 10.06 | 59.3 | 0.00 | 0 | 0/8 |
| mix-both | offsets-only | 15.11 | 88.4 | 0.00 | 0 | 0/8 |
| mix-both | composite-offsets | 16.00 | 91.7 | 0.00 | 0 | 0/8 |
| mix-both | tag-eight | 15.37 | 90.9 | 0.00 | 0 | 0/8 |
| mix-many | DuckDB | 10.96 | 64.5 | 0.00 | 0 | 0/8 |
| mix-many | offsets-only | 16.73 | 102.0 | 0.00 | 0 | 0/8 |
| mix-many | composite-offsets | 16.70 | 101.2 | 0.00 | 0 | 0/8 |
| mix-many | tag-eight | 16.96 | 99.9 | 0.00 | 0 | 0/8 |
| mix-long | DuckDB | 15.65 | 92.9 | 0.00 | 0 | 0/8 |
| mix-long | offsets-only | 15.91 | 91.9 | 0.00 | 0 | 0/8 |
| mix-long | composite-offsets | 16.17 | 95.4 | 0.00 | 0 | 0/8 |
| mix-long | tag-eight | 16.00 | 94.0 | 0.00 | 0 | 0/8 |
| report-Q14-8 | DuckDB | 75.39 | 504.3 | 0.00 | 0 | 0/8 |
| report-Q14-8 | offsets-only | 46.87 | 240.7 | 0.00 | 0 | 0/8 |
| report-Q14-8 | composite-offsets | 48.68 | 250.7 | 0.00 | 0 | 0/8 |
| report-Q14-8 | tag-eight | 47.30 | 239.0 | 0.00 | 0 | 0/8 |
| report-Q11-8 | DuckDB | 14.28 | 76.2 | 0.00 | 0 | 0/8 |
| report-Q11-8 | offsets-only | 10.31 | 47.7 | 0.00 | 0 | 0/8 |
| report-Q11-8 | composite-offsets | 10.51 | 48.7 | 0.00 | 0 | 0/8 |
| report-Q11-8 | tag-eight | 10.42 | 49.5 | 0.00 | 0 | 0/8 |

[solo47-a](solo47-a-stats.csv)
