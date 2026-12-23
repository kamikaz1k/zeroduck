### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 55.15 | 221.0 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | first-measure | 26.24 | 117.8 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | first-late | 26.19 | 120.6 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | first-guide | 26.02 | 118.7 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v47 | 26.35 | 120.2 | 0.00 | 0 | 0/20 |
| report-Q14-100 | DuckDB | 857.15 | 6614.1 | 5.15 | 0 | 14/20 |
| report-Q14-100 | first-measure | 405.50 | 2959.0 | 0.00 | 0 | 4/20 |
| report-Q14-100 | first-late | 390.71 | 2815.4 | 0.00 | 0 | 5/20 |
| report-Q14-100 | first-guide | 391.94 | 2852.8 | 0.00 | 0 | 5/20 |
| report-Q14-100 | v47 | 379.69 | 2722.5 | 0.00 | 0 | 5/20 |
| report-Q11-100 | DuckDB | 117.79 | 886.1 | 0.00 | 0 | 0/20 |
| report-Q11-100 | first-measure | 53.08 | 379.8 | 0.00 | 0 | 0/20 |
| report-Q11-100 | first-late | 50.25 | 359.0 | 0.00 | 0 | 0/20 |
| report-Q11-100 | first-guide | 52.05 | 371.2 | 0.00 | 0 | 0/20 |
| report-Q11-100 | v47 | 52.22 | 363.1 | 0.00 | 0 | 0/20 |
| report-Q9-100 | DuckDB | 421.72 | 3253.3 | 0.00 | 0 | 0/20 |
| report-Q9-100 | first-measure | 214.21 | 1427.7 | 0.00 | 0 | 0/20 |
| report-Q9-100 | first-late | 213.40 | 1412.8 | 0.00 | 0 | 0/20 |
| report-Q9-100 | first-guide | 226.95 | 1511.0 | 0.00 | 0 | 0/20 |
| report-Q9-100 | v47 | 224.12 | 1513.7 | 0.00 | 0 | 0/20 |
| report-Q14-8 | DuckDB | 75.82 | 505.8 | 0.00 | 0 | 0/20 |
| report-Q14-8 | first-measure | 44.70 | 226.0 | 0.00 | 0 | 0/20 |
| report-Q14-8 | first-late | 44.26 | 221.5 | 0.00 | 0 | 0/20 |
| report-Q14-8 | first-guide | 44.35 | 223.4 | 0.00 | 0 | 0/20 |
| report-Q14-8 | v47 | 45.39 | 229.3 | 0.00 | 0 | 0/20 |
| report-Q11-8 | DuckDB | 13.30 | 68.0 | 0.00 | 0 | 0/20 |
| report-Q11-8 | first-measure | 9.28 | 44.8 | 0.00 | 0 | 0/20 |
| report-Q11-8 | first-late | 8.88 | 44.2 | 0.00 | 0 | 0/20 |
| report-Q11-8 | first-guide | 9.15 | 44.2 | 0.00 | 0 | 0/20 |
| report-Q11-8 | v47 | 9.18 | 43.5 | 0.00 | 0 | 0/20 |
| report-Q9-8 | DuckDB | 33.82 | 206.4 | 0.00 | 0 | 0/20 |
| report-Q9-8 | first-measure | 25.35 | 128.5 | 0.00 | 0 | 0/20 |
| report-Q9-8 | first-late | 25.77 | 129.0 | 0.00 | 0 | 0/20 |
| report-Q9-8 | first-guide | 25.71 | 128.4 | 0.00 | 0 | 0/20 |
| report-Q9-8 | v47 | 25.79 | 130.1 | 0.00 | 0 | 0/20 |
| degree-single | DuckDB | 18.42 | 115.0 | 0.00 | 0 | 0/20 |
| degree-single | first-measure | 14.86 | 94.9 | 0.00 | 0 | 0/20 |
| degree-single | first-late | 15.83 | 95.6 | 0.00 | 0 | 0/20 |
| degree-single | first-guide | 17.19 | 103.7 | 0.00 | 0 | 0/20 |
| degree-single | v47 | 18.86 | 116.8 | 0.00 | 0 | 0/20 |
| degree-paired | DuckDB | 27.63 | 159.7 | 0.00 | 0 | 0/20 |
| degree-paired | first-measure | 22.33 | 130.0 | 0.00 | 0 | 0/20 |
| degree-paired | first-late | 19.20 | 114.6 | 0.00 | 0 | 0/20 |
| degree-paired | first-guide | 20.26 | 119.3 | 0.00 | 0 | 0/20 |
| degree-paired | v47 | 20.77 | 121.6 | 0.00 | 0 | 0/20 |
| degree-unique | DuckDB | 27.92 | 184.9 | 0.00 | 0 | 0/20 |
| degree-unique | first-measure | 23.16 | 149.8 | 0.00 | 0 | 0/20 |
| degree-unique | first-late | 23.56 | 152.8 | 0.00 | 0 | 0/20 |
| degree-unique | first-guide | 23.66 | 150.5 | 0.00 | 0 | 0/20 |
| degree-unique | v47 | 23.05 | 149.2 | 0.00 | 0 | 0/20 |
| degree-common | DuckDB | 16.51 | 105.5 | 0.00 | 0 | 0/20 |
| degree-common | first-measure | 12.09 | 74.3 | 0.00 | 0 | 0/20 |
| degree-common | first-late | 12.47 | 77.3 | 0.00 | 0 | 0/20 |
| degree-common | first-guide | 12.60 | 77.8 | 0.00 | 0 | 0/20 |
| degree-common | v47 | 12.07 | 78.9 | 0.00 | 0 | 0/20 |
| distinct-one | DuckDB | 28.12 | 187.4 | 0.00 | 0 | 3/20 |
| distinct-one | first-measure | 22.06 | 140.1 | 0.00 | 0 | 0/20 |
| distinct-one | first-late | 22.45 | 141.9 | 0.00 | 0 | 0/20 |
| distinct-one | first-guide | 22.58 | 143.7 | 0.00 | 0 | 0/20 |
| distinct-one | v47 | 24.00 | 150.8 | 0.00 | 0 | 0/20 |
| distinct-sparse | DuckDB | 6.32 | 31.2 | 0.00 | 0 | 3/20 |
| distinct-sparse | first-measure | 5.72 | 32.2 | 0.00 | 0 | 0/20 |
| distinct-sparse | first-late | 5.59 | 32.7 | 0.00 | 0 | 0/20 |
| distinct-sparse | first-guide | 5.72 | 32.7 | 0.00 | 0 | 0/20 |
| distinct-sparse | v47 | 5.59 | 32.7 | 0.00 | 0 | 0/20 |
| distinct-hot | DuckDB | 18.62 | 117.4 | 0.00 | 0 | 5/20 |
| distinct-hot | first-measure | 9.39 | 54.4 | 0.00 | 0 | 0/20 |
| distinct-hot | first-late | 9.37 | 54.3 | 0.00 | 0 | 0/20 |
| distinct-hot | first-guide | 9.28 | 55.1 | 0.00 | 0 | 0/20 |
| distinct-hot | v47 | 9.40 | 53.8 | 0.00 | 0 | 0/20 |
| distinct-wide | DuckDB | 17.48 | 108.2 | 0.00 | 0 | 2/20 |
| distinct-wide | first-measure | 10.71 | 64.5 | 0.00 | 0 | 0/20 |
| distinct-wide | first-late | 8.85 | 52.5 | 0.00 | 0 | 0/20 |
| distinct-wide | first-guide | 10.58 | 61.4 | 0.00 | 0 | 0/20 |
| distinct-wide | v47 | 9.08 | 52.5 | 0.00 | 0 | 0/20 |
| pairs-taxi | DuckDB | 95.04 | 727.1 | 0.00 | 0 | 0/20 |
| pairs-taxi | first-measure | 167.08 | 1059.4 | 0.00 | 0 | 0/20 |
| pairs-taxi | first-late | 167.57 | 1065.6 | 0.00 | 0 | 0/20 |
| pairs-taxi | first-guide | 170.51 | 1072.2 | 0.00 | 0 | 0/20 |
| pairs-taxi | v47 | 170.35 | 1077.2 | 0.00 | 0 | 0/20 |
| pairs-shuffled | DuckDB | 28.27 | 195.2 | 0.00 | 0 | 0/20 |
| pairs-shuffled | first-measure | 21.15 | 123.3 | 0.00 | 0 | 0/20 |
| pairs-shuffled | first-late | 21.36 | 121.4 | 0.00 | 0 | 0/20 |
| pairs-shuffled | first-guide | 21.28 | 122.9 | 0.00 | 0 | 0/20 |
| pairs-shuffled | v47 | 20.78 | 121.0 | 0.00 | 0 | 0/20 |
| mix-high | DuckDB | 12.40 | 68.5 | 0.00 | 0 | 0/20 |
| mix-high | first-measure | 17.59 | 104.7 | 0.00 | 0 | 0/20 |
| mix-high | first-late | 17.01 | 102.1 | 0.00 | 0 | 0/20 |
| mix-high | first-guide | 17.26 | 102.3 | 0.00 | 0 | 0/20 |
| mix-high | v47 | 16.39 | 93.3 | 0.00 | 0 | 0/20 |
| mix-low | DuckDB | 11.52 | 65.4 | 0.00 | 0 | 0/20 |
| mix-low | first-measure | 15.74 | 92.7 | 0.00 | 0 | 0/20 |
| mix-low | first-late | 17.02 | 96.1 | 0.00 | 0 | 0/20 |
| mix-low | first-guide | 15.70 | 92.0 | 0.00 | 0 | 0/20 |
| mix-low | v47 | 16.08 | 94.6 | 0.00 | 0 | 0/20 |
| report-Q15-8 | DuckDB | 58.84 | 380.8 | 0.00 | 0 | 0/20 |
| report-Q15-8 | first-measure | 47.95 | 244.9 | 0.00 | 0 | 0/20 |
| report-Q15-8 | first-late | 48.12 | 254.4 | 0.00 | 0 | 0/20 |
| report-Q15-8 | first-guide | 47.85 | 243.7 | 0.00 | 0 | 0/20 |
| report-Q15-8 | v47 | 48.37 | 249.2 | 0.00 | 0 | 0/20 |

[late48-a](late48-a-stats.csv)
