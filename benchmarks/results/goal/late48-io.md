### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 55.21 | 221.0 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | first-measure | 26.31 | 118.6 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | first-late | 26.11 | 119.3 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | first-guide | 26.05 | 118.7 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | v47 | 26.15 | 119.3 | 0.00 | 0 | 0/40 |
| report-Q14-100 | DuckDB | 1268.53 | 9744.6 | 3.96 | 0 | 28/40 |
| report-Q14-100 | first-measure | 461.11 | 3408.1 | 0.00 | 0 | 4/40 |
| report-Q14-100 | first-late | 464.55 | 3410.3 | 0.00 | 0 | 5/40 |
| report-Q14-100 | first-guide | 452.17 | 3329.9 | 0.00 | 0 | 5/40 |
| report-Q14-100 | v47 | 429.08 | 3105.7 | 0.00 | 0 | 5/40 |
| report-Q11-100 | DuckDB | 118.06 | 874.9 | 0.00 | 0 | 2/40 |
| report-Q11-100 | first-measure | 52.72 | 379.0 | 0.00 | 0 | 0/40 |
| report-Q11-100 | first-late | 50.51 | 360.1 | 0.00 | 0 | 0/40 |
| report-Q11-100 | first-guide | 51.54 | 360.2 | 0.00 | 0 | 0/40 |
| report-Q11-100 | v47 | 51.90 | 356.0 | 0.00 | 0 | 0/40 |
| report-Q9-100 | DuckDB | 441.42 | 3394.7 | 0.00 | 0 | 0/40 |
| report-Q9-100 | first-measure | 230.25 | 1527.8 | 0.00 | 0 | 0/40 |
| report-Q9-100 | first-late | 243.29 | 1629.5 | 0.00 | 0 | 0/40 |
| report-Q9-100 | first-guide | 235.45 | 1581.9 | 0.00 | 0 | 0/40 |
| report-Q9-100 | v47 | 239.08 | 1616.9 | 0.00 | 0 | 0/40 |
| report-Q14-8 | DuckDB | 79.86 | 543.1 | 0.00 | 0 | 0/40 |
| report-Q14-8 | first-measure | 46.43 | 235.3 | 0.00 | 0 | 0/40 |
| report-Q14-8 | first-late | 45.61 | 233.7 | 0.00 | 0 | 0/40 |
| report-Q14-8 | first-guide | 44.50 | 225.9 | 0.00 | 0 | 0/40 |
| report-Q14-8 | v47 | 46.76 | 244.9 | 0.00 | 0 | 0/40 |
| report-Q11-8 | DuckDB | 13.30 | 68.0 | 0.00 | 0 | 0/40 |
| report-Q11-8 | first-measure | 9.35 | 45.5 | 0.00 | 0 | 0/40 |
| report-Q11-8 | first-late | 9.34 | 45.5 | 0.00 | 0 | 0/40 |
| report-Q11-8 | first-guide | 9.22 | 44.7 | 0.00 | 0 | 0/40 |
| report-Q11-8 | v47 | 9.25 | 44.3 | 0.00 | 0 | 0/40 |
| report-Q9-8 | DuckDB | 34.60 | 214.8 | 0.00 | 0 | 0/40 |
| report-Q9-8 | first-measure | 26.32 | 133.7 | 0.00 | 0 | 0/40 |
| report-Q9-8 | first-late | 27.03 | 138.7 | 0.00 | 0 | 0/40 |
| report-Q9-8 | first-guide | 26.05 | 132.7 | 0.00 | 0 | 0/40 |
| report-Q9-8 | v47 | 26.25 | 131.5 | 0.00 | 0 | 0/40 |
| degree-single | DuckDB | 17.69 | 108.9 | 0.00 | 0 | 0/40 |
| degree-single | first-measure | 15.29 | 96.7 | 0.00 | 0 | 0/40 |
| degree-single | first-late | 16.03 | 99.9 | 0.00 | 0 | 0/40 |
| degree-single | first-guide | 16.52 | 102.5 | 0.00 | 0 | 0/40 |
| degree-single | v47 | 18.40 | 112.5 | 0.00 | 0 | 0/40 |
| degree-paired | DuckDB | 23.79 | 149.3 | 0.00 | 0 | 0/40 |
| degree-paired | first-measure | 20.42 | 125.5 | 0.00 | 0 | 0/40 |
| degree-paired | first-late | 19.55 | 121.3 | 0.00 | 0 | 0/40 |
| degree-paired | first-guide | 19.35 | 117.4 | 0.00 | 0 | 0/40 |
| degree-paired | v47 | 20.21 | 120.1 | 0.00 | 0 | 0/40 |
| degree-unique | DuckDB | 28.26 | 188.1 | 0.00 | 0 | 0/40 |
| degree-unique | first-measure | 23.31 | 152.2 | 0.00 | 0 | 0/40 |
| degree-unique | first-late | 23.69 | 152.8 | 0.00 | 0 | 0/40 |
| degree-unique | first-guide | 23.81 | 150.0 | 0.00 | 0 | 0/40 |
| degree-unique | v47 | 23.17 | 148.4 | 0.00 | 0 | 0/40 |
| degree-common | DuckDB | 16.77 | 106.8 | 0.00 | 0 | 0/40 |
| degree-common | first-measure | 12.46 | 77.1 | 0.00 | 0 | 0/40 |
| degree-common | first-late | 12.68 | 80.1 | 0.00 | 0 | 0/40 |
| degree-common | first-guide | 12.86 | 81.2 | 0.00 | 0 | 0/40 |
| degree-common | v47 | 12.51 | 78.7 | 0.00 | 0 | 0/40 |
| distinct-one | DuckDB | 28.42 | 190.6 | 0.00 | 0 | 6/40 |
| distinct-one | first-measure | 22.28 | 142.3 | 0.00 | 0 | 0/40 |
| distinct-one | first-late | 23.03 | 142.9 | 0.00 | 0 | 0/40 |
| distinct-one | first-guide | 22.34 | 142.7 | 0.00 | 0 | 0/40 |
| distinct-one | v47 | 23.55 | 150.0 | 0.00 | 0 | 0/40 |
| distinct-sparse | DuckDB | 6.52 | 32.3 | 0.00 | 0 | 4/40 |
| distinct-sparse | first-measure | 5.93 | 32.4 | 0.00 | 0 | 0/40 |
| distinct-sparse | first-late | 5.87 | 33.0 | 0.00 | 0 | 0/40 |
| distinct-sparse | first-guide | 5.96 | 33.2 | 0.00 | 0 | 0/40 |
| distinct-sparse | v47 | 5.85 | 33.0 | 0.00 | 0 | 0/40 |
| distinct-hot | DuckDB | 18.89 | 118.8 | 0.00 | 0 | 6/40 |
| distinct-hot | first-measure | 9.51 | 55.5 | 0.00 | 0 | 0/40 |
| distinct-hot | first-late | 9.66 | 55.1 | 0.00 | 0 | 0/40 |
| distinct-hot | first-guide | 9.43 | 55.4 | 0.00 | 0 | 0/40 |
| distinct-hot | v47 | 9.40 | 54.3 | 0.00 | 0 | 0/40 |
| distinct-wide | DuckDB | 18.10 | 114.3 | 0.00 | 0 | 7/40 |
| distinct-wide | first-measure | 10.71 | 61.6 | 0.00 | 0 | 0/40 |
| distinct-wide | first-late | 11.30 | 68.9 | 0.00 | 0 | 0/40 |
| distinct-wide | first-guide | 11.38 | 71.0 | 0.00 | 0 | 0/40 |
| distinct-wide | v47 | 10.33 | 64.5 | 0.00 | 0 | 0/40 |
| pairs-taxi | DuckDB | 99.14 | 752.8 | 0.00 | 0 | 0/40 |
| pairs-taxi | first-measure | 172.81 | 1083.0 | 0.00 | 0 | 0/40 |
| pairs-taxi | first-late | 170.07 | 1078.7 | 0.00 | 0 | 0/40 |
| pairs-taxi | first-guide | 174.36 | 1112.3 | 0.00 | 0 | 0/40 |
| pairs-taxi | v47 | 173.94 | 1099.2 | 0.00 | 0 | 0/40 |
| pairs-shuffled | DuckDB | 32.32 | 218.1 | 0.00 | 0 | 0/40 |
| pairs-shuffled | first-measure | 24.28 | 145.5 | 0.00 | 0 | 0/40 |
| pairs-shuffled | first-late | 23.41 | 138.4 | 0.00 | 0 | 0/40 |
| pairs-shuffled | first-guide | 24.14 | 141.0 | 0.00 | 0 | 0/40 |
| pairs-shuffled | v47 | 23.68 | 143.0 | 0.00 | 0 | 0/40 |
| mix-high | DuckDB | 12.39 | 69.5 | 0.00 | 0 | 0/40 |
| mix-high | first-measure | 16.68 | 98.4 | 0.00 | 0 | 0/40 |
| mix-high | first-late | 17.78 | 104.5 | 0.00 | 0 | 0/40 |
| mix-high | first-guide | 16.79 | 98.8 | 0.00 | 0 | 0/40 |
| mix-high | v47 | 16.50 | 95.2 | 0.00 | 0 | 0/40 |
| mix-low | DuckDB | 11.52 | 65.4 | 0.00 | 0 | 0/40 |
| mix-low | first-measure | 16.41 | 95.3 | 0.00 | 0 | 0/40 |
| mix-low | first-late | 16.65 | 96.9 | 0.00 | 0 | 0/40 |
| mix-low | first-guide | 16.12 | 93.8 | 0.00 | 0 | 0/40 |
| mix-low | v47 | 16.47 | 96.3 | 0.00 | 0 | 0/40 |
| report-Q15-8 | DuckDB | 67.89 | 446.1 | 0.00 | 0 | 0/40 |
| report-Q15-8 | first-measure | 50.23 | 273.1 | 0.00 | 0 | 0/40 |
| report-Q15-8 | first-late | 50.42 | 272.3 | 0.00 | 0 | 0/40 |
| report-Q15-8 | first-guide | 50.37 | 266.0 | 0.00 | 0 | 0/40 |
| report-Q15-8 | v47 | 49.83 | 261.7 | 0.00 | 0 | 0/40 |

[late48-a](late48-a-stats.csv) · [late48-b](late48-b-stats.csv)
