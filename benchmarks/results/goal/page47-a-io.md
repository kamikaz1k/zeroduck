### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 28.33 | 210.4 | 0.00 | 0 | 0/12 |
| NYC taxi | v45 | 9.98 | 75.6 | 0.00 | 0 | 0/12 |
| NYC taxi | page-order | 9.97 | 75.4 | 0.00 | 0 | 0/12 |
| NYC taxi | v46 | 9.89 | 75.1 | 0.00 | 0 | 0/12 |
| Hits regions | DuckDB | 8.47 | 51.7 | 0.00 | 0 | 0/12 |
| Hits regions | v45 | 3.93 | 27.3 | 0.00 | 0 | 0/12 |
| Hits regions | page-order | 3.90 | 27.1 | 0.00 | 0 | 0/12 |
| Hits regions | v46 | 3.91 | 27.0 | 0.00 | 0 | 0/12 |
| Q2 count | DuckDB | 27.79 | 175.5 | 0.00 | 0 | 0/12 |
| Q2 count | v45 | 3.66 | 23.9 | 0.00 | 0 | 0/12 |
| Q2 count | page-order | 3.49 | 23.4 | 0.00 | 0 | 0/12 |
| Q2 count | v46 | 3.62 | 24.4 | 0.00 | 0 | 0/12 |
| URL nonempty | DuckDB | 59.59 | 375.3 | 0.00 | 0 | 0/12 |
| URL nonempty | v45 | 10.63 | 44.1 | 0.00 | 0 | 0/12 |
| URL nonempty | page-order | 10.56 | 41.9 | 0.00 | 0 | 0/12 |
| URL nonempty | v46 | 25.20 | 172.4 | 0.00 | 0 | 0/12 |
| Title nonempty | DuckDB | 84.55 | 554.5 | 0.00 | 0 | 0/12 |
| Title nonempty | v45 | 40.49 | 227.4 | 0.00 | 0 | 0/12 |
| Title nonempty | page-order | 39.88 | 221.7 | 0.00 | 0 | 0/12 |
| Title nonempty | v46 | 49.20 | 315.6 | 0.00 | 0 | 0/12 |
| Model nonempty | DuckDB | 4.10 | 18.9 | 0.00 | 0 | 0/12 |
| Model nonempty | v45 | 0.89 | 3.9 | 0.00 | 0 | 0/12 |
| Model nonempty | page-order | 0.88 | 3.9 | 0.00 | 0 | 0/12 |
| Model nonempty | v46 | 0.84 | 4.0 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | DuckDB | 56.28 | 222.7 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | v45 | 25.06 | 116.1 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | page-order | 26.03 | 118.8 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | v46 | 24.55 | 114.4 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | DuckDB | 33.37 | 133.9 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v45 | 12.40 | 56.0 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | page-order | 12.59 | 56.5 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v46 | 12.28 | 56.1 | 0.00 | 0 | 0/12 |
| find-title | DuckDB | 279.25 | 1810.7 | 0.00 | 0 | 0/12 |
| find-title | v45 | 58.62 | 400.7 | 0.00 | 0 | 0/12 |
| find-title | page-order | 54.00 | 357.6 | 0.00 | 0 | 0/12 |
| find-title | v46 | 55.54 | 376.0 | 0.00 | 0 | 0/12 |
| find-url | DuckDB | 116.48 | 745.8 | 0.00 | 0 | 0/12 |
| find-url | v45 | 39.81 | 248.8 | 0.00 | 0 | 0/12 |
| find-url | page-order | 34.72 | 218.3 | 0.00 | 0 | 0/12 |
| find-url | v46 | 33.31 | 210.5 | 0.00 | 0 | 0/12 |
| report-Q9-8 | DuckDB | 32.86 | 204.1 | 0.00 | 0 | 0/12 |
| report-Q9-8 | v45 | 25.83 | 134.6 | 0.00 | 0 | 0/12 |
| report-Q9-8 | page-order | 23.48 | 121.1 | 0.00 | 0 | 0/12 |
| report-Q9-8 | v46 | 23.35 | 120.0 | 0.00 | 0 | 0/12 |
| report-Q11-8 | DuckDB | 15.32 | 76.3 | 0.00 | 0 | 0/12 |
| report-Q11-8 | v45 | 10.75 | 50.8 | 0.00 | 0 | 0/12 |
| report-Q11-8 | page-order | 10.95 | 49.1 | 0.00 | 0 | 0/12 |
| report-Q11-8 | v46 | 10.42 | 49.3 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 92.47 | 611.7 | 0.00 | 0 | 1/12 |
| report-Q14-8 | v45 | 59.90 | 330.3 | 0.00 | 0 | 0/12 |
| report-Q14-8 | page-order | 52.65 | 292.5 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v46 | 49.88 | 284.1 | 0.00 | 0 | 0/12 |
| report-Q15-8 | DuckDB | 58.19 | 371.8 | 0.00 | 0 | 0/12 |
| report-Q15-8 | v45 | 53.39 | 274.7 | 0.00 | 0 | 0/12 |
| report-Q15-8 | page-order | 49.22 | 264.3 | 0.00 | 0 | 0/12 |
| report-Q15-8 | v46 | 49.40 | 259.6 | 0.00 | 0 | 0/12 |
| users8 | DuckDB | 23.84 | 144.4 | 0.00 | 0 | 0/12 |
| users8 | v45 | 9.86 | 53.9 | 0.00 | 0 | 0/12 |
| users8 | page-order | 9.34 | 50.5 | 0.00 | 0 | 0/12 |
| users8 | v46 | 9.04 | 50.8 | 0.00 | 0 | 0/12 |
| phrases8 | DuckDB | 43.20 | 289.4 | 0.00 | 0 | 0/12 |
| phrases8 | v45 | 34.05 | 205.5 | 0.00 | 0 | 0/12 |
| phrases8 | page-order | 29.49 | 166.1 | 0.00 | 0 | 0/12 |
| phrases8 | v46 | 29.33 | 161.7 | 0.00 | 0 | 0/12 |
| top8 | DuckDB | 41.53 | 255.8 | 0.00 | 0 | 0/12 |
| top8 | v45 | 40.50 | 207.2 | 0.00 | 0 | 0/12 |
| top8 | page-order | 33.50 | 160.7 | 0.00 | 0 | 0/12 |
| top8 | v46 | 32.81 | 161.3 | 0.00 | 0 | 0/12 |

[page47-a](page47-a-stats.csv)
