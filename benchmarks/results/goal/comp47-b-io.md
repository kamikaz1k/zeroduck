### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q11-8 | DuckDB | 12.65 | 66.6 | 0.00 | 0 | 0/10 |
| report-Q11-8 | composite-look | 9.38 | 47.5 | 0.00 | 0 | 0/10 |
| report-Q11-8 | composite-offsets | 10.43 | 46.8 | 0.00 | 0 | 0/10 |
| report-Q11-8 | composite-fast | 10.22 | 48.0 | 0.00 | 0 | 0/10 |
| report-Q11-8 | tag-eight | 9.86 | 47.7 | 0.00 | 0 | 0/10 |
| report-Q14-8 | DuckDB | 83.92 | 566.4 | 0.00 | 0 | 0/10 |
| report-Q14-8 | composite-look | 49.41 | 264.0 | 0.00 | 0 | 0/10 |
| report-Q14-8 | composite-offsets | 49.54 | 256.3 | 0.00 | 0 | 0/10 |
| report-Q14-8 | composite-fast | 48.76 | 249.1 | 0.00 | 0 | 0/10 |
| report-Q14-8 | tag-eight | 50.79 | 270.8 | 0.00 | 0 | 0/10 |
| mix-long | DuckDB | 18.43 | 107.9 | 0.00 | 0 | 0/10 |
| mix-long | composite-look | 16.72 | 98.7 | 0.00 | 0 | 0/10 |
| mix-long | composite-offsets | 17.47 | 102.2 | 0.00 | 0 | 0/10 |
| mix-long | composite-fast | 17.40 | 100.9 | 0.00 | 0 | 0/10 |
| mix-long | tag-eight | 17.21 | 98.5 | 0.00 | 0 | 0/10 |
| mix-many | DuckDB | 11.37 | 66.2 | 0.00 | 0 | 0/10 |
| mix-many | composite-look | 16.73 | 102.5 | 0.00 | 0 | 0/10 |
| mix-many | composite-offsets | 17.14 | 101.2 | 0.00 | 0 | 0/10 |
| mix-many | composite-fast | 17.92 | 105.6 | 0.00 | 0 | 0/10 |
| mix-many | tag-eight | 17.29 | 101.4 | 0.00 | 0 | 0/10 |
| mix-both | DuckDB | 11.08 | 62.7 | 0.00 | 0 | 0/10 |
| mix-both | composite-look | 15.60 | 90.0 | 0.00 | 0 | 0/10 |
| mix-both | composite-offsets | 15.33 | 88.6 | 0.00 | 0 | 0/10 |
| mix-both | composite-fast | 20.19 | 120.0 | 0.00 | 0 | 0/10 |
| mix-both | tag-eight | 18.06 | 105.8 | 0.00 | 0 | 0/10 |
| mix-high | DuckDB | 10.15 | 60.8 | 0.00 | 0 | 0/10 |
| mix-high | composite-look | 15.56 | 91.8 | 0.00 | 0 | 0/10 |
| mix-high | composite-offsets | 16.03 | 95.1 | 0.00 | 0 | 0/10 |
| mix-high | composite-fast | 16.76 | 97.6 | 0.00 | 0 | 0/10 |
| mix-high | tag-eight | 16.01 | 91.4 | 0.00 | 0 | 0/10 |
| mix-low | DuckDB | 11.89 | 64.1 | 0.00 | 0 | 0/10 |
| mix-low | composite-look | 17.62 | 101.9 | 0.00 | 0 | 0/10 |
| mix-low | composite-offsets | 15.87 | 92.5 | 0.00 | 0 | 0/10 |
| mix-low | composite-fast | 15.84 | 91.1 | 0.00 | 0 | 0/10 |
| mix-low | tag-eight | 15.46 | 91.1 | 0.00 | 0 | 0/10 |
| mix-dense | DuckDB | 5.39 | 25.1 | 0.00 | 0 | 0/10 |
| mix-dense | composite-look | 10.46 | 66.4 | 0.00 | 0 | 0/10 |
| mix-dense | composite-offsets | 10.35 | 66.9 | 0.00 | 0 | 0/10 |
| mix-dense | composite-fast | 10.64 | 68.0 | 0.00 | 0 | 0/10 |
| mix-dense | tag-eight | 10.43 | 67.9 | 0.00 | 0 | 0/10 |
| composite-hot | DuckDB | 7.45 | 38.1 | 0.00 | 0 | 0/10 |
| composite-hot | composite-look | 5.99 | 39.4 | 0.00 | 0 | 0/10 |
| composite-hot | composite-offsets | 5.79 | 38.0 | 0.00 | 0 | 0/10 |
| composite-hot | composite-fast | 5.96 | 39.5 | 0.00 | 0 | 0/10 |
| composite-hot | tag-eight | 5.97 | 39.3 | 0.00 | 0 | 0/10 |
| composite-sparse | DuckDB | 5.74 | 28.5 | 0.00 | 0 | 0/10 |
| composite-sparse | composite-look | 5.38 | 30.7 | 0.00 | 0 | 0/10 |
| composite-sparse | composite-offsets | 5.25 | 29.9 | 0.00 | 0 | 0/10 |
| composite-sparse | composite-fast | 5.12 | 30.4 | 0.00 | 0 | 0/10 |
| composite-sparse | tag-eight | 5.48 | 32.5 | 0.00 | 0 | 0/10 |
| composite-one | DuckDB | 22.69 | 139.5 | 0.00 | 0 | 0/10 |
| composite-one | composite-look | 23.67 | 156.1 | 0.00 | 0 | 0/10 |
| composite-one | composite-offsets | 23.68 | 143.5 | 0.00 | 0 | 0/10 |
| composite-one | composite-fast | 26.10 | 175.5 | 0.00 | 0 | 0/10 |
| composite-one | tag-eight | 23.69 | 149.2 | 0.00 | 0 | 0/10 |
| composite-wide | DuckDB | 18.83 | 114.4 | 0.00 | 0 | 0/10 |
| composite-wide | composite-look | 24.93 | 145.3 | 0.00 | 0 | 0/10 |
| composite-wide | composite-offsets | 24.90 | 144.1 | 0.00 | 0 | 0/10 |
| composite-wide | composite-fast | 24.77 | 145.8 | 0.00 | 0 | 0/10 |
| composite-wide | tag-eight | 25.17 | 144.4 | 0.00 | 0 | 0/10 |
| report-Q15-8 | DuckDB | 64.27 | 402.7 | 0.00 | 0 | 0/10 |
| report-Q15-8 | composite-look | 50.77 | 252.1 | 0.00 | 0 | 0/10 |
| report-Q15-8 | composite-offsets | 49.46 | 250.4 | 0.00 | 0 | 0/10 |
| report-Q15-8 | composite-fast | 57.44 | 292.4 | 0.00 | 0 | 0/10 |
| report-Q15-8 | tag-eight | 52.03 | 275.9 | 0.00 | 0 | 0/10 |
| report-Q15-100 | DuckDB | 613.45 | 4742.3 | 0.00 | 0 | 0/10 |
| report-Q15-100 | composite-look | 396.54 | 2882.9 | 0.00 | 0 | 2/10 |
| report-Q15-100 | composite-offsets | 339.95 | 2476.3 | 0.00 | 0 | 1/10 |
| report-Q15-100 | composite-fast | 387.56 | 2866.9 | 0.00 | 0 | 2/10 |
| report-Q15-100 | tag-eight | 398.46 | 2942.1 | 0.00 | 0 | 0/10 |

[comp47-b](comp47-b-stats.csv)
