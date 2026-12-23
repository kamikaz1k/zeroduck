### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q15-100 | DuckDB | 612.44 | 4699.9 | 0.00 | 0 | 1/10 |
| report-Q15-100 | composite-fast | 429.18 | 2995.4 | 0.00 | 0 | 0/10 |
| report-Q15-100 | composite-offsets | 351.75 | 2579.9 | 0.00 | 0 | 0/10 |
| report-Q15-100 | composite-look | 353.77 | 2629.2 | 0.00 | 0 | 0/10 |
| report-Q15-100 | tag-eight | 396.27 | 2952.4 | 0.00 | 0 | 0/10 |
| report-Q15-8 | DuckDB | 60.88 | 402.9 | 0.00 | 0 | 0/10 |
| report-Q15-8 | composite-fast | 58.02 | 267.0 | 0.00 | 0 | 0/10 |
| report-Q15-8 | composite-offsets | 51.51 | 279.0 | 0.00 | 0 | 0/10 |
| report-Q15-8 | composite-look | 49.44 | 259.6 | 0.00 | 0 | 0/10 |
| report-Q15-8 | tag-eight | 53.20 | 266.1 | 0.00 | 0 | 0/10 |
| composite-wide | DuckDB | 17.72 | 113.5 | 0.00 | 0 | 0/10 |
| composite-wide | composite-fast | 24.83 | 147.0 | 0.00 | 0 | 0/10 |
| composite-wide | composite-offsets | 25.13 | 145.1 | 0.00 | 0 | 0/10 |
| composite-wide | composite-look | 27.32 | 158.7 | 0.00 | 0 | 0/10 |
| composite-wide | tag-eight | 25.05 | 146.6 | 0.00 | 0 | 0/10 |
| composite-one | DuckDB | 17.78 | 108.0 | 0.00 | 0 | 0/10 |
| composite-one | composite-fast | 18.71 | 124.1 | 0.00 | 0 | 0/10 |
| composite-one | composite-offsets | 18.26 | 120.1 | 0.00 | 0 | 0/10 |
| composite-one | composite-look | 17.84 | 120.9 | 0.00 | 0 | 0/10 |
| composite-one | tag-eight | 18.92 | 126.8 | 0.00 | 0 | 0/10 |
| composite-sparse | DuckDB | 6.30 | 29.8 | 0.00 | 0 | 0/10 |
| composite-sparse | composite-fast | 5.36 | 31.2 | 0.00 | 0 | 0/10 |
| composite-sparse | composite-offsets | 5.78 | 32.0 | 0.00 | 0 | 0/10 |
| composite-sparse | composite-look | 5.47 | 30.8 | 0.00 | 0 | 0/10 |
| composite-sparse | tag-eight | 5.44 | 31.7 | 0.00 | 0 | 0/10 |
| composite-hot | DuckDB | 7.54 | 38.1 | 0.00 | 0 | 0/10 |
| composite-hot | composite-fast | 5.93 | 39.0 | 0.00 | 0 | 0/10 |
| composite-hot | composite-offsets | 5.87 | 38.8 | 0.00 | 0 | 0/10 |
| composite-hot | composite-look | 5.90 | 38.8 | 0.00 | 0 | 0/10 |
| composite-hot | tag-eight | 6.13 | 40.7 | 0.00 | 0 | 0/10 |
| mix-dense | DuckDB | 5.63 | 26.8 | 0.00 | 0 | 0/10 |
| mix-dense | composite-fast | 10.66 | 68.1 | 0.00 | 0 | 0/10 |
| mix-dense | composite-offsets | 10.39 | 67.5 | 0.00 | 0 | 0/10 |
| mix-dense | composite-look | 10.63 | 68.8 | 0.00 | 0 | 0/10 |
| mix-dense | tag-eight | 10.66 | 67.2 | 0.00 | 0 | 0/10 |
| mix-low | DuckDB | 11.25 | 62.2 | 0.00 | 0 | 0/10 |
| mix-low | composite-fast | 15.48 | 92.1 | 0.00 | 0 | 0/10 |
| mix-low | composite-offsets | 15.44 | 91.8 | 0.00 | 0 | 0/10 |
| mix-low | composite-look | 15.20 | 88.4 | 0.00 | 0 | 0/10 |
| mix-low | tag-eight | 15.03 | 88.0 | 0.00 | 0 | 0/10 |
| mix-high | DuckDB | 12.67 | 70.8 | 0.00 | 0 | 0/10 |
| mix-high | composite-fast | 16.72 | 96.6 | 0.00 | 0 | 0/10 |
| mix-high | composite-offsets | 16.48 | 93.3 | 0.00 | 0 | 0/10 |
| mix-high | composite-look | 16.34 | 97.1 | 0.00 | 0 | 0/10 |
| mix-high | tag-eight | 16.24 | 95.2 | 0.00 | 0 | 0/10 |
| mix-both | DuckDB | 10.36 | 58.7 | 0.00 | 0 | 0/10 |
| mix-both | composite-fast | 16.15 | 93.7 | 0.00 | 0 | 0/10 |
| mix-both | composite-offsets | 17.84 | 103.5 | 0.00 | 0 | 0/10 |
| mix-both | composite-look | 16.42 | 97.0 | 0.00 | 0 | 0/10 |
| mix-both | tag-eight | 16.82 | 98.1 | 0.00 | 0 | 0/10 |
| mix-many | DuckDB | 13.89 | 79.4 | 0.00 | 0 | 0/10 |
| mix-many | composite-fast | 19.57 | 119.5 | 0.00 | 0 | 0/10 |
| mix-many | composite-offsets | 17.77 | 106.7 | 0.00 | 0 | 0/10 |
| mix-many | composite-look | 19.60 | 114.0 | 0.00 | 0 | 0/10 |
| mix-many | tag-eight | 20.07 | 122.9 | 0.00 | 0 | 0/10 |
| mix-long | DuckDB | 17.10 | 104.5 | 0.00 | 0 | 0/10 |
| mix-long | composite-fast | 17.03 | 100.5 | 0.00 | 0 | 0/10 |
| mix-long | composite-offsets | 16.43 | 96.1 | 0.00 | 0 | 0/10 |
| mix-long | composite-look | 16.36 | 97.3 | 0.00 | 0 | 0/10 |
| mix-long | tag-eight | 17.05 | 99.6 | 0.00 | 0 | 0/10 |
| report-Q14-8 | DuckDB | 76.18 | 514.2 | 0.00 | 0 | 0/10 |
| report-Q14-8 | composite-fast | 50.35 | 253.1 | 0.00 | 0 | 0/10 |
| report-Q14-8 | composite-offsets | 52.53 | 280.6 | 0.00 | 0 | 0/10 |
| report-Q14-8 | composite-look | 48.05 | 243.9 | 0.00 | 0 | 0/10 |
| report-Q14-8 | tag-eight | 48.47 | 245.5 | 0.00 | 0 | 0/10 |
| report-Q11-8 | DuckDB | 12.72 | 67.1 | 0.00 | 0 | 0/10 |
| report-Q11-8 | composite-fast | 9.45 | 47.8 | 0.00 | 0 | 0/10 |
| report-Q11-8 | composite-offsets | 9.72 | 46.9 | 0.00 | 0 | 0/10 |
| report-Q11-8 | composite-look | 9.31 | 46.1 | 0.00 | 0 | 0/10 |
| report-Q11-8 | tag-eight | 9.24 | 45.1 | 0.00 | 0 | 0/10 |

[comp47-a](comp47-a-stats.csv)
