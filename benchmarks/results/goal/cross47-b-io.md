### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q6 distinct phrases | DuckDB | 478.05 | 3688.3 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | page-compared | 259.87 | 1910.2 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | page-marker | 272.37 | 1903.8 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | page-offsets | 247.66 | 1806.9 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | page-order | 269.46 | 1976.9 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | DuckDB | 486.29 | 3745.2 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | page-compared | 274.67 | 1984.1 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | page-marker | 292.10 | 2128.0 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | page-offsets | 280.03 | 2042.0 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | page-order | 282.04 | 2083.5 | 0.00 | 0 | 0/20 |
| pairs-shuffled | DuckDB | 29.39 | 202.0 | 0.00 | 0 | 0/20 |
| pairs-shuffled | page-compared | 21.39 | 124.5 | 0.00 | 0 | 0/20 |
| pairs-shuffled | page-marker | 21.62 | 122.0 | 0.00 | 0 | 0/20 |
| pairs-shuffled | page-offsets | 22.12 | 127.5 | 0.00 | 0 | 0/20 |
| pairs-shuffled | page-order | 21.95 | 127.0 | 0.00 | 0 | 0/20 |
| distinct-wide | DuckDB | 23.09 | 138.3 | 0.00 | 0 | 0/20 |
| distinct-wide | page-compared | 10.66 | 59.0 | 0.00 | 0 | 0/20 |
| distinct-wide | page-marker | 13.96 | 81.6 | 0.00 | 0 | 0/20 |
| distinct-wide | page-offsets | 12.97 | 77.5 | 0.00 | 0 | 0/20 |
| distinct-wide | page-order | 12.49 | 65.9 | 0.00 | 0 | 0/20 |
| distinct-sparse | DuckDB | 7.40 | 37.0 | 0.00 | 0 | 2/20 |
| distinct-sparse | page-compared | 6.28 | 35.4 | 0.00 | 0 | 0/20 |
| distinct-sparse | page-marker | 6.27 | 34.1 | 0.00 | 0 | 0/20 |
| distinct-sparse | page-offsets | 6.34 | 35.3 | 0.00 | 0 | 0/20 |
| distinct-sparse | page-order | 6.33 | 35.4 | 0.00 | 0 | 0/20 |
| distinct-hot | DuckDB | 19.54 | 124.4 | 0.00 | 0 | 0/20 |
| distinct-hot | page-compared | 10.26 | 61.5 | 0.00 | 0 | 0/20 |
| distinct-hot | page-marker | 10.17 | 59.4 | 0.00 | 0 | 0/20 |
| distinct-hot | page-offsets | 9.92 | 59.0 | 0.00 | 0 | 0/20 |
| distinct-hot | page-order | 10.21 | 60.7 | 0.00 | 0 | 0/20 |
| mix-dense | DuckDB | 5.50 | 25.5 | 0.00 | 0 | 0/20 |
| mix-dense | page-compared | 10.41 | 66.5 | 0.00 | 0 | 0/20 |
| mix-dense | page-marker | 10.45 | 67.7 | 0.00 | 0 | 0/20 |
| mix-dense | page-offsets | 10.50 | 67.8 | 0.00 | 0 | 0/20 |
| mix-dense | page-order | 10.75 | 67.7 | 0.00 | 0 | 0/20 |
| mix-long | DuckDB | 15.94 | 97.1 | 0.00 | 0 | 0/20 |
| mix-long | page-compared | 16.28 | 93.1 | 0.00 | 0 | 0/20 |
| mix-long | page-marker | 16.23 | 94.8 | 0.00 | 0 | 0/20 |
| mix-long | page-offsets | 16.30 | 93.3 | 0.00 | 0 | 0/20 |
| mix-long | page-order | 16.55 | 96.1 | 0.00 | 0 | 0/20 |
| mix-high | DuckDB | 10.65 | 62.9 | 0.00 | 0 | 0/20 |
| mix-high | page-compared | 15.56 | 91.8 | 0.00 | 0 | 0/20 |
| mix-high | page-marker | 15.43 | 91.0 | 0.00 | 0 | 0/20 |
| mix-high | page-offsets | 15.86 | 94.6 | 0.00 | 0 | 0/20 |
| mix-high | page-order | 15.56 | 94.3 | 0.00 | 0 | 0/20 |
| mix-low | DuckDB | 12.25 | 67.9 | 0.00 | 0 | 0/20 |
| mix-low | page-compared | 15.47 | 90.2 | 0.00 | 0 | 0/20 |
| mix-low | page-marker | 16.81 | 97.8 | 0.00 | 0 | 0/20 |
| mix-low | page-offsets | 16.95 | 98.4 | 0.00 | 0 | 0/20 |
| mix-low | page-order | 15.88 | 93.2 | 0.00 | 0 | 0/20 |
| composite-wide | DuckDB | 18.29 | 114.8 | 0.00 | 0 | 0/20 |
| composite-wide | page-compared | 25.70 | 149.1 | 0.00 | 0 | 0/20 |
| composite-wide | page-marker | 24.67 | 144.8 | 0.00 | 0 | 0/20 |
| composite-wide | page-offsets | 24.97 | 146.8 | 0.00 | 0 | 0/20 |
| composite-wide | page-order | 24.65 | 144.1 | 0.00 | 0 | 0/20 |
| composite-hot | DuckDB | 7.17 | 38.3 | 0.00 | 0 | 0/20 |
| composite-hot | page-compared | 5.85 | 38.6 | 0.00 | 0 | 0/20 |
| composite-hot | page-marker | 6.06 | 39.7 | 0.00 | 0 | 0/20 |
| composite-hot | page-offsets | 5.80 | 38.1 | 0.00 | 0 | 0/20 |
| composite-hot | page-order | 5.85 | 38.9 | 0.00 | 0 | 0/20 |
| report-Q15-8 | DuckDB | 58.35 | 374.1 | 0.00 | 0 | 0/20 |
| report-Q15-8 | page-compared | 49.03 | 253.1 | 0.00 | 0 | 0/20 |
| report-Q15-8 | page-marker | 49.16 | 255.4 | 0.00 | 0 | 0/20 |
| report-Q15-8 | page-offsets | 48.83 | 249.1 | 0.00 | 0 | 0/20 |
| report-Q15-8 | page-order | 52.55 | 283.0 | 0.00 | 0 | 0/20 |
| report-Q14-8 | DuckDB | 77.89 | 529.5 | 0.00 | 0 | 0/20 |
| report-Q14-8 | page-compared | 45.94 | 236.4 | 0.00 | 0 | 0/20 |
| report-Q14-8 | page-marker | 46.00 | 238.4 | 0.00 | 0 | 0/20 |
| report-Q14-8 | page-offsets | 49.18 | 251.7 | 0.00 | 0 | 0/20 |
| report-Q14-8 | page-order | 48.47 | 246.5 | 0.00 | 0 | 0/20 |
| report-Q11-8 | DuckDB | 13.17 | 67.5 | 0.00 | 0 | 0/20 |
| report-Q11-8 | page-compared | 9.11 | 44.7 | 0.00 | 0 | 0/20 |
| report-Q11-8 | page-marker | 9.16 | 45.7 | 0.00 | 0 | 0/20 |
| report-Q11-8 | page-offsets | 9.45 | 45.8 | 0.00 | 0 | 0/20 |
| report-Q11-8 | page-order | 9.48 | 47.0 | 0.00 | 0 | 0/20 |
| report-Q9-8 | DuckDB | 34.95 | 211.1 | 0.00 | 0 | 0/20 |
| report-Q9-8 | page-compared | 29.36 | 139.7 | 0.00 | 0 | 0/20 |
| report-Q9-8 | page-marker | 27.24 | 139.2 | 0.00 | 0 | 0/20 |
| report-Q9-8 | page-offsets | 28.21 | 137.1 | 0.00 | 0 | 0/20 |
| report-Q9-8 | page-order | 27.07 | 133.4 | 0.00 | 0 | 0/20 |
| report-Q9-100 | DuckDB | 482.80 | 3743.4 | 0.00 | 0 | 0/20 |
| report-Q9-100 | page-compared | 232.69 | 1568.8 | 0.00 | 0 | 0/20 |
| report-Q9-100 | page-marker | 240.03 | 1600.8 | 0.00 | 0 | 0/20 |
| report-Q9-100 | page-offsets | 227.80 | 1547.5 | 0.00 | 0 | 0/20 |
| report-Q9-100 | page-order | 223.93 | 1519.3 | 0.00 | 0 | 0/20 |
| report-Q11-100 | DuckDB | 123.30 | 924.1 | 0.00 | 0 | 0/20 |
| report-Q11-100 | page-compared | 53.38 | 366.2 | 0.00 | 0 | 0/20 |
| report-Q11-100 | page-marker | 53.29 | 380.5 | 0.00 | 0 | 0/20 |
| report-Q11-100 | page-offsets | 56.54 | 395.2 | 0.00 | 0 | 0/20 |
| report-Q11-100 | page-order | 56.47 | 405.0 | 0.00 | 0 | 0/20 |
| report-Q14-100 | DuckDB | 1252.06 | 9732.3 | 0.00 | 0 | 9/20 |
| report-Q14-100 | page-compared | 517.79 | 3789.8 | 0.00 | 0 | 0/20 |
| report-Q14-100 | page-marker | 503.82 | 3693.6 | 0.00 | 0 | 0/20 |
| report-Q14-100 | page-offsets | 531.54 | 3906.8 | 0.00 | 0 | 0/20 |
| report-Q14-100 | page-order | 512.31 | 3692.7 | 0.00 | 0 | 0/20 |
| report-Q15-100 | DuckDB | 880.09 | 6676.9 | 0.00 | 0 | 0/20 |
| report-Q15-100 | page-compared | 467.65 | 3473.1 | 0.00 | 0 | 0/20 |
| report-Q15-100 | page-marker | 578.85 | 4258.7 | 0.00 | 0 | 0/20 |
| report-Q15-100 | page-offsets | 438.40 | 3220.7 | 0.00 | 0 | 0/20 |
| report-Q15-100 | page-order | 547.71 | 4065.2 | 0.00 | 0 | 0/20 |

[cross47-b](cross47-b-stats.csv)
