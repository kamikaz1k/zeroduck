### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | v47 | 25.96 | 118.6 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | DuckDB | 60.44 | 234.2 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | first-check | 26.70 | 121.8 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | first-measure | 26.57 | 122.7 | 0.00 | 0 | 0/12 |
| report-Q15-8 | v47 | 48.03 | 241.4 | 0.00 | 0 | 0/12 |
| report-Q15-8 | DuckDB | 59.42 | 372.7 | 0.00 | 0 | 0/12 |
| report-Q15-8 | first-check | 48.20 | 250.3 | 0.00 | 0 | 0/12 |
| report-Q15-8 | first-measure | 49.32 | 248.4 | 0.00 | 0 | 0/12 |
| mix-low | v47 | 15.93 | 94.1 | 0.00 | 0 | 0/12 |
| mix-low | DuckDB | 12.50 | 67.5 | 0.00 | 0 | 0/12 |
| mix-low | first-check | 16.65 | 99.7 | 0.00 | 0 | 0/12 |
| mix-low | first-measure | 15.45 | 92.5 | 0.00 | 0 | 0/12 |
| mix-high | v47 | 16.58 | 97.6 | 0.00 | 0 | 0/12 |
| mix-high | DuckDB | 11.38 | 64.1 | 0.00 | 0 | 0/12 |
| mix-high | first-check | 16.25 | 98.3 | 0.00 | 0 | 0/12 |
| mix-high | first-measure | 16.98 | 100.2 | 0.00 | 0 | 0/12 |
| pairs-shuffled | v47 | 21.48 | 122.9 | 0.00 | 0 | 0/12 |
| pairs-shuffled | DuckDB | 28.81 | 200.3 | 0.00 | 0 | 0/12 |
| pairs-shuffled | first-check | 20.92 | 121.2 | 0.00 | 0 | 0/12 |
| pairs-shuffled | first-measure | 21.13 | 121.2 | 0.00 | 0 | 0/12 |
| pairs-taxi | v47 | 161.19 | 1028.0 | 0.00 | 0 | 0/12 |
| pairs-taxi | DuckDB | 99.59 | 759.6 | 0.00 | 0 | 0/12 |
| pairs-taxi | first-check | 169.46 | 1071.7 | 0.00 | 0 | 0/12 |
| pairs-taxi | first-measure | 171.55 | 1081.6 | 0.00 | 0 | 0/12 |
| distinct-wide | v47 | 12.26 | 72.8 | 0.00 | 0 | 0/12 |
| distinct-wide | DuckDB | 19.61 | 123.2 | 0.00 | 0 | 1/12 |
| distinct-wide | first-check | 12.37 | 66.2 | 0.00 | 0 | 0/12 |
| distinct-wide | first-measure | 10.26 | 58.3 | 0.00 | 0 | 0/12 |
| distinct-hot | v47 | 9.21 | 52.3 | 0.00 | 0 | 0/12 |
| distinct-hot | DuckDB | 17.85 | 111.4 | 0.00 | 0 | 1/12 |
| distinct-hot | first-check | 9.15 | 53.4 | 0.00 | 0 | 0/12 |
| distinct-hot | first-measure | 9.60 | 55.3 | 0.00 | 0 | 0/12 |
| distinct-sparse | v47 | 5.69 | 31.5 | 0.00 | 0 | 0/12 |
| distinct-sparse | DuckDB | 6.40 | 32.1 | 0.00 | 0 | 2/12 |
| distinct-sparse | first-check | 5.54 | 31.3 | 0.00 | 0 | 0/12 |
| distinct-sparse | first-measure | 5.65 | 32.5 | 0.00 | 0 | 0/12 |
| distinct-one | v47 | 22.27 | 145.3 | 0.00 | 0 | 0/12 |
| distinct-one | DuckDB | 27.03 | 185.4 | 0.00 | 0 | 1/12 |
| distinct-one | first-check | 21.54 | 138.8 | 0.00 | 0 | 0/12 |
| distinct-one | first-measure | 22.10 | 142.1 | 0.00 | 0 | 0/12 |
| degree-common | v47 | 11.93 | 76.7 | 0.00 | 0 | 0/12 |
| degree-common | DuckDB | 14.97 | 97.8 | 0.00 | 0 | 0/12 |
| degree-common | first-check | 10.84 | 68.6 | 0.00 | 0 | 0/12 |
| degree-common | first-measure | 13.38 | 87.0 | 0.00 | 0 | 0/12 |
| degree-unique | v47 | 23.87 | 153.1 | 0.00 | 0 | 0/12 |
| degree-unique | DuckDB | 25.38 | 169.5 | 0.00 | 0 | 0/12 |
| degree-unique | first-check | 22.66 | 147.0 | 0.00 | 0 | 0/12 |
| degree-unique | first-measure | 22.39 | 144.1 | 0.00 | 0 | 0/12 |
| degree-paired | v47 | 18.16 | 112.6 | 0.00 | 0 | 0/12 |
| degree-paired | DuckDB | 17.58 | 110.9 | 0.00 | 0 | 0/12 |
| degree-paired | first-check | 18.27 | 115.5 | 0.00 | 0 | 0/12 |
| degree-paired | first-measure | 17.85 | 113.7 | 0.00 | 0 | 0/12 |
| degree-single | v47 | 18.19 | 110.0 | 0.00 | 0 | 0/12 |
| degree-single | DuckDB | 17.53 | 106.3 | 0.00 | 0 | 0/12 |
| degree-single | first-check | 15.59 | 100.3 | 0.00 | 0 | 0/12 |
| degree-single | first-measure | 15.04 | 92.1 | 0.00 | 0 | 0/12 |
| report-Q9-8 | v47 | 25.43 | 126.7 | 0.00 | 0 | 0/12 |
| report-Q9-8 | DuckDB | 32.96 | 203.1 | 0.00 | 0 | 0/12 |
| report-Q9-8 | first-check | 25.63 | 129.5 | 0.00 | 0 | 0/12 |
| report-Q9-8 | first-measure | 25.82 | 128.1 | 0.00 | 0 | 0/12 |
| report-Q11-8 | v47 | 9.91 | 46.5 | 0.00 | 0 | 0/12 |
| report-Q11-8 | DuckDB | 14.43 | 73.3 | 0.00 | 0 | 0/12 |
| report-Q11-8 | first-check | 10.18 | 47.9 | 0.00 | 0 | 0/12 |
| report-Q11-8 | first-measure | 10.07 | 47.5 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v47 | 46.27 | 241.5 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 89.97 | 608.1 | 0.00 | 0 | 1/12 |
| report-Q14-8 | first-check | 43.52 | 223.6 | 0.00 | 0 | 0/12 |
| report-Q14-8 | first-measure | 43.89 | 222.8 | 0.00 | 0 | 0/12 |
| report-Q9-100 | v47 | 216.53 | 1444.4 | 0.00 | 0 | 0/12 |
| report-Q9-100 | DuckDB | 455.79 | 3515.6 | 0.00 | 0 | 0/12 |
| report-Q9-100 | first-check | 224.47 | 1508.3 | 0.00 | 0 | 0/12 |
| report-Q9-100 | first-measure | 212.44 | 1431.1 | 0.00 | 0 | 0/12 |
| report-Q11-100 | v47 | 51.09 | 360.9 | 0.00 | 0 | 0/12 |
| report-Q11-100 | DuckDB | 119.47 | 880.6 | 0.00 | 0 | 0/12 |
| report-Q11-100 | first-check | 51.25 | 361.3 | 0.00 | 0 | 0/12 |
| report-Q11-100 | first-measure | 52.48 | 359.1 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v47 | 412.05 | 2951.8 | 0.00 | 0 | 4/12 |
| report-Q14-100 | DuckDB | 917.42 | 7105.3 | 1.23 | 0 | 8/12 |
| report-Q14-100 | first-check | 422.87 | 3094.7 | 0.00 | 0 | 5/12 |
| report-Q14-100 | first-measure | 362.15 | 2641.0 | 0.00 | 0 | 1/12 |

[first48-b](first48-b-stats.csv)
