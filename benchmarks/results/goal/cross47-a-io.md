### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q6 distinct phrases | DuckDB | 511.79 | 3822.7 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | page-offsets | 291.98 | 2122.0 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | page-marker | 304.17 | 2216.7 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | page-compared | 277.60 | 1989.3 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | page-order | 268.44 | 1961.2 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | DuckDB | 785.98 | 6025.5 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | page-offsets | 361.54 | 2564.6 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | page-marker | 353.27 | 2584.5 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | page-compared | 312.17 | 2290.2 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | page-order | 345.30 | 2521.0 | 0.00 | 0 | 0/20 |
| report-Q15-100 | DuckDB | 622.24 | 4814.3 | 0.00 | 0 | 1/20 |
| report-Q15-100 | page-offsets | 387.07 | 2817.0 | 0.00 | 0 | 1/20 |
| report-Q15-100 | page-marker | 394.45 | 2890.6 | 0.00 | 0 | 0/20 |
| report-Q15-100 | page-compared | 386.34 | 2811.0 | 0.00 | 0 | 2/20 |
| report-Q15-100 | page-order | 424.46 | 3094.0 | 0.00 | 0 | 1/20 |
| report-Q14-100 | DuckDB | 1095.02 | 8470.0 | 12.30 | 0 | 18/20 |
| report-Q14-100 | page-offsets | 515.44 | 3747.9 | 0.00 | 0 | 3/20 |
| report-Q14-100 | page-marker | 465.79 | 3392.2 | 0.00 | 0 | 3/20 |
| report-Q14-100 | page-compared | 462.69 | 3340.7 | 0.00 | 0 | 4/20 |
| report-Q14-100 | page-order | 494.84 | 3638.9 | 0.00 | 0 | 4/20 |
| report-Q11-100 | DuckDB | 135.94 | 1022.9 | 0.00 | 0 | 0/20 |
| report-Q11-100 | page-offsets | 67.29 | 475.1 | 0.00 | 0 | 0/20 |
| report-Q11-100 | page-marker | 55.77 | 403.9 | 0.00 | 0 | 0/20 |
| report-Q11-100 | page-compared | 57.77 | 407.4 | 0.00 | 0 | 0/20 |
| report-Q11-100 | page-order | 60.80 | 433.7 | 0.00 | 0 | 0/20 |
| report-Q9-100 | DuckDB | 453.74 | 3507.0 | 0.00 | 0 | 0/20 |
| report-Q9-100 | page-offsets | 235.94 | 1585.6 | 0.00 | 0 | 0/20 |
| report-Q9-100 | page-marker | 238.76 | 1627.4 | 0.00 | 0 | 0/20 |
| report-Q9-100 | page-compared | 240.52 | 1612.0 | 0.00 | 0 | 0/20 |
| report-Q9-100 | page-order | 246.81 | 1672.1 | 0.00 | 0 | 0/20 |
| report-Q9-8 | DuckDB | 41.89 | 253.1 | 0.00 | 0 | 0/20 |
| report-Q9-8 | page-offsets | 31.64 | 153.7 | 0.00 | 0 | 0/20 |
| report-Q9-8 | page-marker | 33.43 | 159.8 | 0.00 | 0 | 0/20 |
| report-Q9-8 | page-compared | 34.17 | 168.1 | 0.00 | 0 | 0/20 |
| report-Q9-8 | page-order | 30.87 | 150.5 | 0.00 | 0 | 0/20 |
| report-Q11-8 | DuckDB | 13.88 | 71.1 | 0.00 | 0 | 0/20 |
| report-Q11-8 | page-offsets | 10.46 | 49.7 | 0.00 | 0 | 0/20 |
| report-Q11-8 | page-marker | 9.91 | 46.6 | 0.00 | 0 | 0/20 |
| report-Q11-8 | page-compared | 9.84 | 45.9 | 0.00 | 0 | 0/20 |
| report-Q11-8 | page-order | 10.23 | 48.3 | 0.00 | 0 | 0/20 |
| report-Q14-8 | DuckDB | 89.55 | 601.2 | 0.00 | 0 | 0/20 |
| report-Q14-8 | page-offsets | 58.04 | 306.8 | 0.00 | 0 | 0/20 |
| report-Q14-8 | page-marker | 51.55 | 268.0 | 0.00 | 0 | 0/20 |
| report-Q14-8 | page-compared | 52.05 | 268.4 | 0.00 | 0 | 0/20 |
| report-Q14-8 | page-order | 53.94 | 286.7 | 0.00 | 0 | 0/20 |
| report-Q15-8 | DuckDB | 60.42 | 392.6 | 0.00 | 0 | 0/20 |
| report-Q15-8 | page-offsets | 49.41 | 260.5 | 0.00 | 0 | 0/20 |
| report-Q15-8 | page-marker | 49.00 | 249.1 | 0.00 | 0 | 0/20 |
| report-Q15-8 | page-compared | 49.10 | 253.3 | 0.00 | 0 | 0/20 |
| report-Q15-8 | page-order | 52.80 | 274.1 | 0.00 | 0 | 0/20 |
| composite-hot | DuckDB | 7.59 | 40.0 | 0.00 | 0 | 0/20 |
| composite-hot | page-offsets | 6.25 | 39.7 | 0.00 | 0 | 0/20 |
| composite-hot | page-marker | 6.36 | 40.5 | 0.00 | 0 | 0/20 |
| composite-hot | page-compared | 6.22 | 39.9 | 0.00 | 0 | 0/20 |
| composite-hot | page-order | 6.35 | 41.6 | 0.00 | 0 | 0/20 |
| composite-wide | DuckDB | 18.18 | 116.6 | 0.00 | 0 | 0/20 |
| composite-wide | page-offsets | 25.25 | 147.7 | 0.00 | 0 | 0/20 |
| composite-wide | page-marker | 26.15 | 149.6 | 0.00 | 0 | 0/20 |
| composite-wide | page-compared | 25.40 | 146.1 | 0.00 | 0 | 0/20 |
| composite-wide | page-order | 25.63 | 147.7 | 0.00 | 0 | 0/20 |
| mix-low | DuckDB | 11.04 | 64.2 | 0.00 | 0 | 0/20 |
| mix-low | page-offsets | 15.79 | 93.8 | 0.00 | 0 | 0/20 |
| mix-low | page-marker | 15.72 | 92.9 | 0.00 | 0 | 0/20 |
| mix-low | page-compared | 15.99 | 93.8 | 0.00 | 0 | 0/20 |
| mix-low | page-order | 15.86 | 91.6 | 0.00 | 0 | 0/20 |
| mix-high | DuckDB | 11.63 | 63.2 | 0.00 | 0 | 0/20 |
| mix-high | page-offsets | 15.82 | 92.1 | 0.00 | 0 | 0/20 |
| mix-high | page-marker | 15.60 | 90.8 | 0.00 | 0 | 0/20 |
| mix-high | page-compared | 15.82 | 92.0 | 0.00 | 0 | 0/20 |
| mix-high | page-order | 15.82 | 91.8 | 0.00 | 0 | 0/20 |
| mix-long | DuckDB | 15.90 | 94.0 | 0.00 | 0 | 0/20 |
| mix-long | page-offsets | 16.25 | 92.1 | 0.00 | 0 | 0/20 |
| mix-long | page-marker | 15.93 | 92.3 | 0.00 | 0 | 0/20 |
| mix-long | page-compared | 16.03 | 93.1 | 0.00 | 0 | 0/20 |
| mix-long | page-order | 16.45 | 93.2 | 0.00 | 0 | 0/20 |
| mix-dense | DuckDB | 5.42 | 25.1 | 0.00 | 0 | 0/20 |
| mix-dense | page-offsets | 10.71 | 68.2 | 0.00 | 0 | 0/20 |
| mix-dense | page-marker | 10.42 | 66.6 | 0.00 | 0 | 0/20 |
| mix-dense | page-compared | 10.44 | 67.5 | 0.00 | 0 | 0/20 |
| mix-dense | page-order | 10.56 | 67.2 | 0.00 | 0 | 0/20 |
| distinct-hot | DuckDB | 17.59 | 113.0 | 0.00 | 0 | 0/20 |
| distinct-hot | page-offsets | 9.11 | 52.5 | 0.00 | 0 | 0/20 |
| distinct-hot | page-marker | 9.13 | 52.5 | 0.00 | 0 | 0/20 |
| distinct-hot | page-compared | 9.06 | 51.9 | 0.00 | 0 | 0/20 |
| distinct-hot | page-order | 9.06 | 52.4 | 0.00 | 0 | 0/20 |
| distinct-sparse | DuckDB | 7.05 | 35.3 | 0.00 | 0 | 6/20 |
| distinct-sparse | page-offsets | 6.05 | 33.5 | 0.00 | 0 | 0/20 |
| distinct-sparse | page-marker | 6.36 | 34.8 | 0.00 | 0 | 0/20 |
| distinct-sparse | page-compared | 5.93 | 33.9 | 0.00 | 0 | 0/20 |
| distinct-sparse | page-order | 6.15 | 35.0 | 0.00 | 0 | 0/20 |
| distinct-wide | DuckDB | 18.80 | 116.4 | 0.00 | 0 | 0/20 |
| distinct-wide | page-offsets | 11.11 | 62.2 | 0.00 | 0 | 0/20 |
| distinct-wide | page-marker | 13.57 | 81.0 | 0.00 | 0 | 0/20 |
| distinct-wide | page-compared | 10.29 | 59.5 | 0.00 | 0 | 0/20 |
| distinct-wide | page-order | 12.19 | 76.6 | 0.00 | 0 | 0/20 |
| pairs-shuffled | DuckDB | 28.86 | 204.7 | 0.00 | 0 | 0/20 |
| pairs-shuffled | page-offsets | 22.59 | 133.1 | 0.00 | 0 | 0/20 |
| pairs-shuffled | page-marker | 21.88 | 125.2 | 0.00 | 0 | 0/20 |
| pairs-shuffled | page-compared | 22.34 | 127.7 | 0.00 | 0 | 0/20 |
| pairs-shuffled | page-order | 21.33 | 124.0 | 0.00 | 0 | 0/20 |

[cross47-a](cross47-a-stats.csv)
