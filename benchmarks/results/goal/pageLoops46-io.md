### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 32.13 | 237.0 | 0.00 | 0 | 0/12 |
| NYC taxi | page-loops | 11.32 | 85.3 | 0.00 | 0 | 0/12 |
| NYC taxi | id-high | 12.62 | 95.6 | 0.00 | 0 | 0/12 |
| NYC taxi | v45 | 13.00 | 97.0 | 0.00 | 0 | 0/12 |
| Hits regions | DuckDB | 8.08 | 50.5 | 0.00 | 0 | 0/12 |
| Hits regions | page-loops | 3.90 | 27.0 | 0.00 | 0 | 0/12 |
| Hits regions | id-high | 3.84 | 26.7 | 0.00 | 0 | 0/12 |
| Hits regions | v45 | 3.82 | 26.7 | 0.00 | 0 | 0/12 |
| SF10 lineitem | DuckDB | 115.48 | 901.5 | 0.00 | 0 | 0/12 |
| SF10 lineitem | page-loops | 46.74 | 349.7 | 0.00 | 0 | 0/12 |
| SF10 lineitem | id-high | 44.86 | 341.6 | 0.00 | 0 | 0/12 |
| SF10 lineitem | v45 | 45.62 | 357.0 | 0.00 | 0 | 0/12 |
| Q8 grouped count | DuckDB | 27.78 | 182.4 | 0.00 | 0 | 0/12 |
| Q8 grouped count | page-loops | 3.26 | 20.2 | 0.00 | 0 | 0/12 |
| Q8 grouped count | id-high | 2.96 | 19.0 | 0.00 | 0 | 0/12 |
| Q8 grouped count | v45 | 3.06 | 18.7 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | DuckDB | 71.56 | 270.1 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | page-loops | 34.41 | 176.7 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | id-high | 32.71 | 153.8 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | v45 | 30.17 | 153.3 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | DuckDB | 38.74 | 170.5 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | page-loops | 15.48 | 73.4 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | id-high | 14.14 | 63.6 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v45 | 13.78 | 63.7 | 0.00 | 0 | 0/12 |
| Q5 distinct users | DuckDB | 326.29 | 2525.7 | 0.00 | 0 | 0/12 |
| Q5 distinct users | page-loops | 102.54 | 703.7 | 0.00 | 0 | 0/12 |
| Q5 distinct users | id-high | 100.44 | 696.2 | 0.00 | 0 | 0/12 |
| Q5 distinct users | v45 | 102.11 | 700.2 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | DuckDB | 377.21 | 2900.6 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | page-loops | 258.43 | 1813.3 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | id-high | 254.43 | 1803.5 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | v45 | 250.28 | 1757.1 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | DuckDB | 417.97 | 3204.1 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | page-loops | 294.50 | 1930.4 | 0.00 | 0 | 1/12 |
| Q13 phrase ranking | id-high | 306.11 | 2021.1 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | v45 | 311.77 | 2046.1 | 0.00 | 0 | 1/12 |
| self-spread-group | DuckDB | 21.86 | 122.7 | 0.00 | 0 | 0/12 |
| self-spread-group | page-loops | 12.89 | 87.6 | 0.00 | 0 | 0/12 |
| self-spread-group | id-high | 13.67 | 91.9 | 0.00 | 0 | 0/12 |
| self-spread-group | v45 | 14.05 | 92.1 | 0.00 | 0 | 0/12 |
| self-many-group | DuckDB | 42.84 | 298.2 | 0.00 | 0 | 0/12 |
| self-many-group | page-loops | 45.37 | 291.2 | 0.00 | 0 | 0/12 |
| self-many-group | id-high | 44.05 | 295.3 | 0.00 | 0 | 0/12 |
| self-many-group | v45 | 48.17 | 312.2 | 0.00 | 0 | 0/12 |
| self-dict-group | DuckDB | 5.52 | 29.6 | 0.00 | 0 | 0/12 |
| self-dict-group | page-loops | 3.61 | 24.3 | 0.00 | 0 | 0/12 |
| self-dict-group | id-high | 3.59 | 24.0 | 0.00 | 0 | 0/12 |
| self-dict-group | v45 | 3.56 | 23.4 | 0.00 | 0 | 0/12 |
| self-hot-group | DuckDB | 18.98 | 120.5 | 0.00 | 0 | 0/12 |
| self-hot-group | page-loops | 13.94 | 99.8 | 0.00 | 0 | 0/12 |
| self-hot-group | id-high | 13.12 | 91.0 | 0.00 | 0 | 0/12 |
| self-hot-group | v45 | 13.29 | 93.3 | 0.00 | 0 | 0/12 |
| exact-Title-8 | DuckDB | 178.76 | 1224.9 | 0.00 | 0 | 1/12 |
| exact-Title-8 | page-loops | 165.84 | 960.1 | 0.00 | 0 | 1/12 |
| exact-Title-8 | id-high | 151.71 | 889.9 | 0.00 | 0 | 0/12 |
| exact-Title-8 | v45 | 151.59 | 944.9 | 0.00 | 0 | 0/12 |
| exact-URL-8 | DuckDB | 144.98 | 965.5 | 0.00 | 0 | 0/12 |
| exact-URL-8 | page-loops | 128.03 | 733.5 | 0.00 | 0 | 0/12 |
| exact-URL-8 | id-high | 132.22 | 732.6 | 0.00 | 0 | 0/12 |
| exact-URL-8 | v45 | 130.32 | 745.6 | 0.00 | 0 | 0/12 |
| distinct-wide | DuckDB | 17.82 | 112.5 | 0.00 | 0 | 1/12 |
| distinct-wide | page-loops | 12.02 | 77.1 | 0.00 | 0 | 0/12 |
| distinct-wide | id-high | 13.13 | 82.7 | 0.00 | 0 | 0/12 |
| distinct-wide | v45 | 13.25 | 86.3 | 0.00 | 0 | 0/12 |
| distinct-hot | DuckDB | 16.93 | 109.6 | 0.00 | 0 | 2/12 |
| distinct-hot | page-loops | 8.91 | 54.1 | 0.00 | 0 | 0/12 |
| distinct-hot | id-high | 9.31 | 54.8 | 0.00 | 0 | 0/12 |
| distinct-hot | v45 | 9.29 | 53.1 | 0.00 | 0 | 0/12 |
| distinct-sparse | DuckDB | 6.99 | 35.8 | 0.00 | 0 | 2/12 |
| distinct-sparse | page-loops | 7.26 | 38.0 | 0.00 | 0 | 0/12 |
| distinct-sparse | id-high | 7.18 | 38.0 | 0.00 | 0 | 0/12 |
| distinct-sparse | v45 | 7.87 | 40.2 | 0.00 | 0 | 0/12 |
| distinct-one | DuckDB | 32.15 | 219.9 | 0.00 | 0 | 4/12 |
| distinct-one | page-loops | 24.64 | 150.0 | 0.00 | 0 | 0/12 |
| distinct-one | id-high | 23.07 | 143.9 | 0.00 | 0 | 0/12 |
| distinct-one | v45 | 22.68 | 141.8 | 0.00 | 0 | 0/12 |
| pairs-shuffled | DuckDB | 34.31 | 236.8 | 0.00 | 0 | 0/12 |
| pairs-shuffled | page-loops | 21.83 | 125.5 | 0.00 | 0 | 0/12 |
| pairs-shuffled | id-high | 22.45 | 131.8 | 0.00 | 0 | 0/12 |
| pairs-shuffled | v45 | 23.03 | 135.8 | 0.00 | 0 | 0/12 |
| pairs-runs | DuckDB | 15.95 | 107.4 | 0.00 | 0 | 0/12 |
| pairs-runs | page-loops | 7.61 | 42.0 | 0.00 | 0 | 0/12 |
| pairs-runs | id-high | 7.59 | 42.9 | 0.00 | 0 | 0/12 |
| pairs-runs | v45 | 7.27 | 42.1 | 0.00 | 0 | 0/12 |
| composite-sparse | DuckDB | 5.85 | 28.1 | 0.00 | 0 | 0/12 |
| composite-sparse | page-loops | 5.73 | 31.9 | 0.00 | 0 | 0/12 |
| composite-sparse | id-high | 5.88 | 33.8 | 0.00 | 0 | 0/12 |
| composite-sparse | v45 | 5.87 | 33.1 | 0.00 | 0 | 0/12 |
| composite-wide | DuckDB | 17.82 | 110.6 | 0.00 | 0 | 0/12 |
| composite-wide | page-loops | 27.99 | 164.3 | 0.00 | 0 | 0/12 |
| composite-wide | id-high | 28.64 | 167.2 | 0.00 | 0 | 0/12 |
| composite-wide | v45 | 29.71 | 170.7 | 0.00 | 0 | 0/12 |
| composite-one | DuckDB | 16.61 | 106.5 | 0.00 | 0 | 0/12 |
| composite-one | page-loops | 19.75 | 123.6 | 0.00 | 0 | 0/12 |
| composite-one | id-high | 20.26 | 128.2 | 0.00 | 0 | 0/12 |
| composite-one | v45 | 19.68 | 127.8 | 0.00 | 0 | 0/12 |
| composite-hot | DuckDB | 7.74 | 40.9 | 0.00 | 0 | 0/12 |
| composite-hot | page-loops | 6.55 | 39.6 | 0.00 | 0 | 0/12 |
| composite-hot | id-high | 6.59 | 42.2 | 0.00 | 0 | 0/12 |
| composite-hot | v45 | 6.24 | 38.3 | 0.00 | 0 | 0/12 |
| report-Q15-8 | DuckDB | 59.78 | 386.8 | 0.00 | 0 | 0/12 |
| report-Q15-8 | page-loops | 54.32 | 267.8 | 0.00 | 0 | 0/12 |
| report-Q15-8 | id-high | 56.88 | 282.7 | 0.00 | 0 | 0/12 |
| report-Q15-8 | v45 | 54.87 | 272.9 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 75.72 | 502.7 | 0.00 | 0 | 0/12 |
| report-Q14-8 | page-loops | 49.04 | 248.3 | 0.00 | 0 | 0/12 |
| report-Q14-8 | id-high | 50.60 | 256.7 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v45 | 52.17 | 257.5 | 0.00 | 0 | 0/12 |
| report-Q11-8 | DuckDB | 12.98 | 64.8 | 0.00 | 0 | 0/12 |
| report-Q11-8 | page-loops | 9.51 | 45.6 | 0.00 | 0 | 0/12 |
| report-Q11-8 | id-high | 8.96 | 45.5 | 0.00 | 0 | 0/12 |
| report-Q11-8 | v45 | 9.69 | 49.1 | 0.00 | 0 | 0/12 |
| report-Q9-8 | DuckDB | 32.98 | 198.5 | 0.00 | 0 | 0/12 |
| report-Q9-8 | page-loops | 26.73 | 137.9 | 0.00 | 0 | 0/12 |
| report-Q9-8 | id-high | 28.33 | 133.5 | 0.00 | 0 | 0/12 |
| report-Q9-8 | v45 | 27.71 | 141.8 | 0.00 | 0 | 0/12 |
| report-Q15-100 | DuckDB | 612.47 | 4712.8 | 0.00 | 0 | 0/12 |
| report-Q15-100 | page-loops | 416.40 | 2800.1 | 0.00 | 0 | 0/12 |
| report-Q15-100 | id-high | 452.56 | 3104.9 | 0.00 | 0 | 0/12 |
| report-Q15-100 | v45 | 431.87 | 2955.2 | 0.00 | 0 | 0/12 |
| report-Q14-100 | DuckDB | 896.24 | 6893.0 | 0.00 | 0 | 4/12 |
| report-Q14-100 | page-loops | 425.55 | 2857.4 | 0.00 | 0 | 2/12 |
| report-Q14-100 | id-high | 445.66 | 2994.5 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v45 | 499.76 | 3444.5 | 0.00 | 0 | 0/12 |
| report-Q11-100 | DuckDB | 118.71 | 875.2 | 0.00 | 0 | 0/12 |
| report-Q11-100 | page-loops | 54.91 | 379.4 | 0.00 | 0 | 0/12 |
| report-Q11-100 | id-high | 52.99 | 382.5 | 0.00 | 0 | 0/12 |
| report-Q11-100 | v45 | 62.69 | 456.0 | 0.00 | 0 | 0/12 |
| report-Q9-100 | DuckDB | 433.32 | 3318.7 | 0.00 | 0 | 0/12 |
| report-Q9-100 | page-loops | 237.96 | 1614.4 | 0.00 | 0 | 0/12 |
| report-Q9-100 | id-high | 237.69 | 1620.9 | 0.00 | 0 | 1/12 |
| report-Q9-100 | v45 | 249.61 | 1705.5 | 0.00 | 0 | 0/12 |

[pageLoops46](pageLoops46-stats.csv)
