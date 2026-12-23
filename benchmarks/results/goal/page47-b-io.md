### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 29.50 | 211.4 | 0.00 | 0 | 0/12 |
| NYC taxi | page-order | 10.64 | 76.9 | 0.00 | 0 | 0/12 |
| NYC taxi | v45 | 10.12 | 76.4 | 0.00 | 0 | 0/12 |
| NYC taxi | v46 | 10.12 | 76.5 | 0.00 | 0 | 0/12 |
| Hits regions | DuckDB | 12.47 | 67.4 | 0.00 | 0 | 0/12 |
| Hits regions | page-order | 7.13 | 38.4 | 0.00 | 0 | 0/12 |
| Hits regions | v45 | 5.42 | 35.4 | 0.00 | 0 | 0/12 |
| Hits regions | v46 | 7.07 | 39.0 | 0.00 | 0 | 0/12 |
| Q2 count | DuckDB | 29.30 | 188.3 | 0.00 | 0 | 0/12 |
| Q2 count | page-order | 4.04 | 26.7 | 0.00 | 0 | 0/12 |
| Q2 count | v45 | 4.20 | 27.4 | 0.00 | 0 | 0/12 |
| Q2 count | v46 | 4.11 | 27.1 | 0.00 | 0 | 0/12 |
| URL nonempty | DuckDB | 45.97 | 298.0 | 0.00 | 0 | 0/12 |
| URL nonempty | page-order | 10.34 | 37.6 | 0.00 | 0 | 0/12 |
| URL nonempty | v45 | 10.23 | 38.7 | 0.00 | 0 | 0/12 |
| URL nonempty | v46 | 23.43 | 155.8 | 0.00 | 0 | 0/12 |
| Title nonempty | DuckDB | 85.47 | 548.1 | 0.00 | 0 | 0/12 |
| Title nonempty | page-order | 38.65 | 217.6 | 0.00 | 0 | 0/12 |
| Title nonempty | v45 | 38.40 | 211.1 | 0.00 | 0 | 0/12 |
| Title nonempty | v46 | 53.57 | 340.1 | 0.00 | 0 | 0/12 |
| Model nonempty | DuckDB | 4.86 | 21.9 | 0.00 | 0 | 0/12 |
| Model nonempty | page-order | 1.03 | 4.6 | 0.00 | 0 | 0/12 |
| Model nonempty | v45 | 0.93 | 4.3 | 0.00 | 0 | 0/12 |
| Model nonempty | v46 | 0.96 | 4.2 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | DuckDB | 54.95 | 227.2 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | page-order | 25.89 | 120.3 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | v45 | 25.57 | 119.0 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | v46 | 25.02 | 115.6 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | DuckDB | 37.72 | 159.7 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | page-order | 13.70 | 62.2 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v45 | 13.10 | 59.4 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v46 | 13.62 | 62.1 | 0.00 | 0 | 0/12 |
| top8 | DuckDB | 42.34 | 269.4 | 0.00 | 0 | 0/12 |
| top8 | page-order | 32.89 | 160.0 | 0.00 | 0 | 0/12 |
| top8 | v45 | 35.55 | 179.1 | 0.00 | 0 | 0/12 |
| top8 | v46 | 31.96 | 167.7 | 0.00 | 0 | 0/12 |
| phrases8 | DuckDB | 37.30 | 238.0 | 0.00 | 0 | 0/12 |
| phrases8 | page-order | 26.20 | 143.6 | 0.00 | 0 | 0/12 |
| phrases8 | v45 | 29.70 | 157.7 | 0.00 | 0 | 0/12 |
| phrases8 | v46 | 26.69 | 145.7 | 0.00 | 0 | 0/12 |
| users8 | DuckDB | 22.83 | 142.4 | 0.00 | 0 | 0/12 |
| users8 | page-order | 9.12 | 50.1 | 0.00 | 0 | 0/12 |
| users8 | v45 | 9.10 | 50.2 | 0.00 | 0 | 0/12 |
| users8 | v46 | 9.18 | 49.6 | 0.00 | 0 | 0/12 |
| report-Q15-8 | DuckDB | 59.88 | 380.0 | 0.00 | 0 | 0/12 |
| report-Q15-8 | page-order | 50.67 | 257.7 | 0.00 | 0 | 0/12 |
| report-Q15-8 | v45 | 54.21 | 279.9 | 0.00 | 0 | 0/12 |
| report-Q15-8 | v46 | 50.67 | 269.4 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 81.75 | 547.1 | 0.00 | 0 | 0/12 |
| report-Q14-8 | page-order | 45.24 | 235.8 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v45 | 49.30 | 255.8 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v46 | 45.29 | 236.2 | 0.00 | 0 | 0/12 |
| report-Q11-8 | DuckDB | 12.98 | 66.8 | 0.00 | 0 | 0/12 |
| report-Q11-8 | page-order | 8.19 | 42.0 | 0.00 | 0 | 0/12 |
| report-Q11-8 | v45 | 9.01 | 46.7 | 0.00 | 0 | 0/12 |
| report-Q11-8 | v46 | 8.18 | 41.3 | 0.00 | 0 | 0/12 |
| report-Q9-8 | DuckDB | 33.05 | 199.8 | 0.00 | 0 | 0/12 |
| report-Q9-8 | page-order | 23.48 | 121.6 | 0.00 | 0 | 0/12 |
| report-Q9-8 | v45 | 26.16 | 138.8 | 0.00 | 0 | 0/12 |
| report-Q9-8 | v46 | 23.71 | 121.6 | 0.00 | 0 | 0/12 |
| find-url | DuckDB | 114.94 | 751.4 | 0.00 | 0 | 0/12 |
| find-url | page-order | 34.88 | 221.3 | 0.00 | 0 | 0/12 |
| find-url | v45 | 42.03 | 263.5 | 0.00 | 0 | 0/12 |
| find-url | v46 | 34.74 | 212.6 | 0.00 | 0 | 0/12 |
| find-title | DuckDB | 261.92 | 1737.9 | 0.00 | 0 | 0/12 |
| find-title | page-order | 52.52 | 348.6 | 0.00 | 0 | 0/12 |
| find-title | v45 | 56.11 | 377.4 | 0.00 | 0 | 0/12 |
| find-title | v46 | 52.93 | 349.7 | 0.00 | 0 | 0/12 |

[page47-b](page47-b-stats.csv)
