### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 55.84 | 222.9 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | first-guide | 26.09 | 118.9 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | first-late | 25.91 | 117.5 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | first-measure | 26.34 | 120.2 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v47 | 26.03 | 118.8 | 0.00 | 0 | 0/20 |
| report-Q15-8 | DuckDB | 78.91 | 519.5 | 0.00 | 0 | 0/20 |
| report-Q15-8 | first-guide | 62.58 | 341.2 | 0.00 | 0 | 0/20 |
| report-Q15-8 | first-late | 58.38 | 329.0 | 0.00 | 0 | 0/20 |
| report-Q15-8 | first-measure | 63.58 | 376.7 | 0.00 | 0 | 0/20 |
| report-Q15-8 | v47 | 55.74 | 300.7 | 0.00 | 0 | 0/20 |
| mix-low | DuckDB | 11.56 | 65.0 | 0.00 | 0 | 0/20 |
| mix-low | first-guide | 16.38 | 95.6 | 0.00 | 0 | 0/20 |
| mix-low | first-late | 16.57 | 99.2 | 0.00 | 0 | 0/20 |
| mix-low | first-measure | 17.58 | 100.0 | 0.00 | 0 | 0/20 |
| mix-low | v47 | 16.80 | 96.7 | 0.00 | 0 | 0/20 |
| mix-high | DuckDB | 12.39 | 71.1 | 0.00 | 0 | 0/20 |
| mix-high | first-guide | 16.50 | 96.0 | 0.00 | 0 | 0/20 |
| mix-high | first-late | 18.23 | 106.3 | 0.00 | 0 | 0/20 |
| mix-high | first-measure | 16.32 | 95.8 | 0.00 | 0 | 0/20 |
| mix-high | v47 | 16.76 | 97.7 | 0.00 | 0 | 0/20 |
| pairs-shuffled | DuckDB | 40.35 | 278.2 | 0.00 | 0 | 0/20 |
| pairs-shuffled | first-guide | 27.71 | 164.1 | 0.00 | 0 | 0/20 |
| pairs-shuffled | first-late | 27.73 | 163.2 | 0.00 | 0 | 0/20 |
| pairs-shuffled | first-measure | 31.31 | 185.6 | 0.00 | 0 | 0/20 |
| pairs-shuffled | v47 | 32.46 | 201.1 | 0.00 | 0 | 0/20 |
| pairs-taxi | DuckDB | 108.14 | 826.6 | 0.00 | 0 | 0/20 |
| pairs-taxi | first-guide | 207.62 | 1337.3 | 0.00 | 0 | 0/20 |
| pairs-taxi | first-late | 172.36 | 1085.2 | 0.00 | 0 | 0/20 |
| pairs-taxi | first-measure | 190.44 | 1218.8 | 0.00 | 0 | 0/20 |
| pairs-taxi | v47 | 175.09 | 1109.5 | 0.00 | 0 | 0/20 |
| distinct-wide | DuckDB | 22.26 | 135.0 | 0.00 | 0 | 5/20 |
| distinct-wide | first-guide | 12.87 | 81.1 | 0.00 | 0 | 0/20 |
| distinct-wide | first-late | 13.31 | 80.1 | 0.00 | 0 | 0/20 |
| distinct-wide | first-measure | 10.58 | 59.8 | 0.00 | 0 | 0/20 |
| distinct-wide | v47 | 12.47 | 70.8 | 0.00 | 0 | 0/20 |
| distinct-hot | DuckDB | 19.50 | 119.7 | 0.00 | 0 | 1/20 |
| distinct-hot | first-guide | 10.01 | 58.5 | 0.00 | 0 | 0/20 |
| distinct-hot | first-late | 9.88 | 58.3 | 0.00 | 0 | 0/20 |
| distinct-hot | first-measure | 9.76 | 56.0 | 0.00 | 0 | 0/20 |
| distinct-hot | v47 | 9.36 | 54.9 | 0.00 | 0 | 0/20 |
| distinct-sparse | DuckDB | 7.08 | 34.4 | 0.00 | 0 | 1/20 |
| distinct-sparse | first-guide | 6.40 | 35.6 | 0.00 | 0 | 0/20 |
| distinct-sparse | first-late | 6.19 | 34.4 | 0.00 | 0 | 0/20 |
| distinct-sparse | first-measure | 6.24 | 33.8 | 0.00 | 0 | 0/20 |
| distinct-sparse | v47 | 6.16 | 34.6 | 0.00 | 0 | 0/20 |
| distinct-one | DuckDB | 29.00 | 195.1 | 0.00 | 0 | 3/20 |
| distinct-one | first-guide | 22.15 | 142.0 | 0.00 | 0 | 0/20 |
| distinct-one | first-late | 23.28 | 145.5 | 0.00 | 0 | 0/20 |
| distinct-one | first-measure | 22.47 | 145.3 | 0.00 | 0 | 0/20 |
| distinct-one | v47 | 22.93 | 147.9 | 0.00 | 0 | 0/20 |
| degree-common | DuckDB | 17.59 | 108.0 | 0.00 | 0 | 0/20 |
| degree-common | first-guide | 13.42 | 84.7 | 0.00 | 0 | 0/20 |
| degree-common | first-late | 12.77 | 82.2 | 0.00 | 0 | 0/20 |
| degree-common | first-measure | 12.95 | 81.7 | 0.00 | 0 | 0/20 |
| degree-common | v47 | 12.83 | 78.0 | 0.00 | 0 | 0/20 |
| degree-unique | DuckDB | 28.48 | 188.9 | 0.00 | 0 | 0/20 |
| degree-unique | first-guide | 23.98 | 150.0 | 0.00 | 0 | 0/20 |
| degree-unique | first-late | 24.21 | 153.0 | 0.00 | 0 | 0/20 |
| degree-unique | first-measure | 23.62 | 154.3 | 0.00 | 0 | 0/20 |
| degree-unique | v47 | 23.35 | 146.8 | 0.00 | 0 | 0/20 |
| degree-paired | DuckDB | 21.69 | 132.5 | 0.00 | 0 | 0/20 |
| degree-paired | first-guide | 18.46 | 116.2 | 0.00 | 0 | 0/20 |
| degree-paired | first-late | 19.81 | 124.5 | 0.00 | 0 | 0/20 |
| degree-paired | first-measure | 19.21 | 120.4 | 0.00 | 0 | 0/20 |
| degree-paired | v47 | 19.45 | 117.9 | 0.00 | 0 | 0/20 |
| degree-single | DuckDB | 17.36 | 104.9 | 0.00 | 0 | 0/20 |
| degree-single | first-guide | 15.56 | 96.2 | 0.00 | 0 | 0/20 |
| degree-single | first-late | 16.16 | 101.0 | 0.00 | 0 | 0/20 |
| degree-single | first-measure | 15.54 | 98.5 | 0.00 | 0 | 0/20 |
| degree-single | v47 | 17.67 | 109.9 | 0.00 | 0 | 0/20 |
| report-Q9-8 | DuckDB | 39.22 | 249.1 | 0.00 | 0 | 0/20 |
| report-Q9-8 | first-guide | 28.24 | 139.9 | 0.00 | 0 | 0/20 |
| report-Q9-8 | first-late | 29.08 | 151.8 | 0.00 | 0 | 0/20 |
| report-Q9-8 | first-measure | 31.78 | 155.1 | 0.00 | 0 | 0/20 |
| report-Q9-8 | v47 | 28.87 | 147.1 | 0.00 | 0 | 0/20 |
| report-Q11-8 | DuckDB | 13.63 | 68.0 | 0.00 | 0 | 0/20 |
| report-Q11-8 | first-guide | 10.11 | 47.0 | 0.00 | 0 | 0/20 |
| report-Q11-8 | first-late | 10.38 | 49.3 | 0.00 | 0 | 0/20 |
| report-Q11-8 | first-measure | 9.75 | 46.7 | 0.00 | 0 | 0/20 |
| report-Q11-8 | v47 | 9.85 | 47.7 | 0.00 | 0 | 0/20 |
| report-Q14-8 | DuckDB | 94.03 | 635.2 | 0.00 | 0 | 0/20 |
| report-Q14-8 | first-guide | 47.42 | 256.9 | 0.00 | 0 | 0/20 |
| report-Q14-8 | first-late | 47.95 | 258.5 | 0.00 | 0 | 0/20 |
| report-Q14-8 | first-measure | 48.11 | 246.1 | 0.00 | 0 | 0/20 |
| report-Q14-8 | v47 | 48.81 | 261.2 | 0.00 | 0 | 0/20 |
| report-Q9-100 | DuckDB | 499.54 | 3870.4 | 0.00 | 0 | 0/20 |
| report-Q9-100 | first-guide | 240.15 | 1625.9 | 0.00 | 0 | 0/20 |
| report-Q9-100 | first-late | 256.26 | 1742.2 | 0.00 | 0 | 0/20 |
| report-Q9-100 | first-measure | 243.63 | 1602.8 | 0.00 | 0 | 0/20 |
| report-Q9-100 | v47 | 243.39 | 1671.9 | 0.00 | 0 | 0/20 |
| report-Q11-100 | DuckDB | 118.41 | 871.7 | 0.00 | 0 | 2/20 |
| report-Q11-100 | first-guide | 49.74 | 352.5 | 0.00 | 0 | 0/20 |
| report-Q11-100 | first-late | 50.99 | 361.1 | 0.00 | 0 | 0/20 |
| report-Q11-100 | first-measure | 52.41 | 374.2 | 0.00 | 0 | 0/20 |
| report-Q11-100 | v47 | 51.81 | 352.8 | 0.00 | 0 | 0/20 |
| report-Q14-100 | DuckDB | 1775.36 | 13798.7 | 3.67 | 0 | 14/20 |
| report-Q14-100 | first-guide | 699.84 | 5061.1 | 0.00 | 0 | 0/20 |
| report-Q14-100 | first-late | 600.26 | 4494.2 | 0.00 | 0 | 0/20 |
| report-Q14-100 | first-measure | 731.62 | 5389.2 | 0.00 | 0 | 0/20 |
| report-Q14-100 | v47 | 579.31 | 4330.0 | 0.00 | 0 | 0/20 |

[late48-b](late48-b-stats.csv)
