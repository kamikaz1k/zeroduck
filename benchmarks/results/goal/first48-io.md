### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | v47 | 25.96 | 118.9 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | DuckDB | 58.73 | 229.2 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | first-measure | 26.38 | 120.2 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | first-check | 26.58 | 121.5 | 0.00 | 0 | 0/24 |
| report-Q14-100 | v47 | 401.36 | 2850.0 | 0.00 | 0 | 6/24 |
| report-Q14-100 | DuckDB | 889.28 | 6882.8 | 0.90 | 0 | 13/24 |
| report-Q14-100 | first-measure | 367.40 | 2647.5 | 0.00 | 0 | 6/24 |
| report-Q14-100 | first-check | 393.01 | 2864.1 | 0.00 | 0 | 8/24 |
| report-Q11-100 | v47 | 52.20 | 372.4 | 0.00 | 0 | 0/24 |
| report-Q11-100 | DuckDB | 122.87 | 931.4 | 0.00 | 0 | 0/24 |
| report-Q11-100 | first-measure | 52.60 | 362.9 | 0.00 | 0 | 0/24 |
| report-Q11-100 | first-check | 51.89 | 362.1 | 0.00 | 0 | 0/24 |
| report-Q9-100 | v47 | 216.53 | 1451.7 | 0.00 | 0 | 0/24 |
| report-Q9-100 | DuckDB | 428.90 | 3320.1 | 0.00 | 0 | 0/24 |
| report-Q9-100 | first-measure | 212.41 | 1435.2 | 0.00 | 0 | 0/24 |
| report-Q9-100 | first-check | 219.59 | 1474.0 | 0.00 | 0 | 0/24 |
| report-Q14-8 | v47 | 46.27 | 237.5 | 0.00 | 0 | 0/24 |
| report-Q14-8 | DuckDB | 84.99 | 574.3 | 0.00 | 0 | 1/24 |
| report-Q14-8 | first-measure | 44.04 | 224.9 | 0.00 | 0 | 0/24 |
| report-Q14-8 | first-check | 44.00 | 224.7 | 0.00 | 0 | 0/24 |
| report-Q11-8 | v47 | 9.98 | 47.6 | 0.00 | 0 | 0/24 |
| report-Q11-8 | DuckDB | 14.66 | 73.1 | 0.00 | 0 | 0/24 |
| report-Q11-8 | first-measure | 10.07 | 47.6 | 0.00 | 0 | 0/24 |
| report-Q11-8 | first-check | 10.39 | 48.3 | 0.00 | 0 | 0/24 |
| report-Q9-8 | v47 | 25.61 | 127.4 | 0.00 | 0 | 0/24 |
| report-Q9-8 | DuckDB | 32.47 | 202.9 | 0.00 | 0 | 0/24 |
| report-Q9-8 | first-measure | 26.01 | 128.2 | 0.00 | 0 | 0/24 |
| report-Q9-8 | first-check | 26.14 | 130.1 | 0.00 | 0 | 0/24 |
| degree-single | v47 | 17.83 | 110.8 | 0.00 | 0 | 0/24 |
| degree-single | DuckDB | 17.21 | 105.4 | 0.00 | 0 | 0/24 |
| degree-single | first-measure | 15.08 | 92.6 | 0.00 | 0 | 0/24 |
| degree-single | first-check | 15.37 | 97.3 | 0.00 | 0 | 0/24 |
| degree-paired | v47 | 18.61 | 113.6 | 0.00 | 0 | 0/24 |
| degree-paired | DuckDB | 17.43 | 110.2 | 0.00 | 0 | 0/24 |
| degree-paired | first-measure | 18.24 | 116.4 | 0.00 | 0 | 0/24 |
| degree-paired | first-check | 18.14 | 113.8 | 0.00 | 0 | 0/24 |
| degree-unique | v47 | 24.23 | 153.5 | 0.00 | 0 | 0/24 |
| degree-unique | DuckDB | 27.26 | 176.4 | 0.00 | 0 | 0/24 |
| degree-unique | first-measure | 22.77 | 147.1 | 0.00 | 0 | 0/24 |
| degree-unique | first-check | 23.07 | 148.3 | 0.00 | 0 | 0/24 |
| degree-common | v47 | 12.15 | 79.2 | 0.00 | 0 | 0/24 |
| degree-common | DuckDB | 15.66 | 98.6 | 0.00 | 0 | 0/24 |
| degree-common | first-measure | 13.36 | 85.5 | 0.00 | 0 | 0/24 |
| degree-common | first-check | 11.29 | 70.2 | 0.00 | 0 | 0/24 |
| distinct-one | v47 | 22.27 | 146.1 | 0.00 | 0 | 0/24 |
| distinct-one | DuckDB | 28.90 | 191.5 | 0.00 | 0 | 4/24 |
| distinct-one | first-measure | 23.12 | 148.1 | 0.00 | 0 | 0/24 |
| distinct-one | first-check | 21.84 | 139.3 | 0.00 | 0 | 0/24 |
| distinct-sparse | v47 | 5.84 | 31.9 | 0.00 | 0 | 0/24 |
| distinct-sparse | DuckDB | 6.21 | 31.7 | 0.00 | 0 | 4/24 |
| distinct-sparse | first-measure | 5.56 | 32.1 | 0.00 | 0 | 0/24 |
| distinct-sparse | first-check | 5.47 | 31.4 | 0.00 | 0 | 0/24 |
| distinct-hot | v47 | 9.23 | 53.7 | 0.00 | 0 | 0/24 |
| distinct-hot | DuckDB | 18.13 | 112.4 | 0.00 | 0 | 4/24 |
| distinct-hot | first-measure | 9.69 | 56.0 | 0.00 | 0 | 0/24 |
| distinct-hot | first-check | 9.51 | 54.2 | 0.00 | 0 | 0/24 |
| distinct-wide | v47 | 10.91 | 59.7 | 0.00 | 0 | 0/24 |
| distinct-wide | DuckDB | 20.19 | 123.4 | 0.00 | 0 | 5/24 |
| distinct-wide | first-measure | 11.79 | 61.1 | 0.00 | 0 | 0/24 |
| distinct-wide | first-check | 12.23 | 66.2 | 0.00 | 0 | 0/24 |
| pairs-taxi | v47 | 176.15 | 1093.1 | 0.00 | 0 | 0/24 |
| pairs-taxi | DuckDB | 103.50 | 788.1 | 0.00 | 0 | 0/24 |
| pairs-taxi | first-measure | 174.71 | 1119.8 | 0.00 | 0 | 0/24 |
| pairs-taxi | first-check | 173.12 | 1102.0 | 0.00 | 0 | 0/24 |
| pairs-shuffled | v47 | 21.44 | 122.2 | 0.00 | 0 | 0/24 |
| pairs-shuffled | DuckDB | 28.81 | 200.3 | 0.00 | 0 | 0/24 |
| pairs-shuffled | first-measure | 21.01 | 121.7 | 0.00 | 0 | 0/24 |
| pairs-shuffled | first-check | 20.95 | 122.0 | 0.00 | 0 | 0/24 |
| mix-high | v47 | 16.09 | 96.8 | 0.00 | 0 | 0/24 |
| mix-high | DuckDB | 11.11 | 64.0 | 0.00 | 0 | 0/24 |
| mix-high | first-measure | 16.47 | 96.6 | 0.00 | 0 | 0/24 |
| mix-high | first-check | 15.72 | 93.2 | 0.00 | 0 | 0/24 |
| mix-low | v47 | 15.29 | 90.2 | 0.00 | 0 | 0/24 |
| mix-low | DuckDB | 11.11 | 63.7 | 0.00 | 0 | 0/24 |
| mix-low | first-measure | 15.32 | 89.2 | 0.00 | 0 | 0/24 |
| mix-low | first-check | 15.82 | 91.0 | 0.00 | 0 | 0/24 |
| report-Q15-8 | v47 | 48.10 | 244.9 | 0.00 | 0 | 0/24 |
| report-Q15-8 | DuckDB | 59.26 | 377.3 | 0.00 | 0 | 0/24 |
| report-Q15-8 | first-measure | 48.63 | 246.1 | 0.00 | 0 | 0/24 |
| report-Q15-8 | first-check | 48.17 | 249.2 | 0.00 | 0 | 0/24 |

[first48-a](first48-a-stats.csv) · [first48-b](first48-b-stats.csv)
