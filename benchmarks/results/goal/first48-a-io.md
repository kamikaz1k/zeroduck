### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | v47 | 25.98 | 118.9 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | DuckDB | 57.09 | 226.7 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | first-measure | 26.20 | 118.9 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | first-check | 26.32 | 119.9 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v47 | 393.36 | 2795.1 | 0.00 | 0 | 2/12 |
| report-Q14-100 | DuckDB | 832.15 | 6419.1 | 0.00 | 0 | 5/12 |
| report-Q14-100 | first-measure | 370.70 | 2691.6 | 0.00 | 0 | 5/12 |
| report-Q14-100 | first-check | 373.92 | 2733.3 | 0.00 | 0 | 3/12 |
| report-Q11-100 | v47 | 59.53 | 410.7 | 0.00 | 0 | 0/12 |
| report-Q11-100 | DuckDB | 124.61 | 945.6 | 0.00 | 0 | 0/12 |
| report-Q11-100 | first-measure | 53.50 | 370.7 | 0.00 | 0 | 0/12 |
| report-Q11-100 | first-check | 56.82 | 393.5 | 0.00 | 0 | 0/12 |
| report-Q9-100 | v47 | 215.90 | 1451.7 | 0.00 | 0 | 0/12 |
| report-Q9-100 | DuckDB | 404.57 | 3142.3 | 0.00 | 0 | 0/12 |
| report-Q9-100 | first-measure | 212.25 | 1437.9 | 0.00 | 0 | 0/12 |
| report-Q9-100 | first-check | 214.69 | 1440.1 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v47 | 47.20 | 232.8 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 81.24 | 560.3 | 0.00 | 0 | 0/12 |
| report-Q14-8 | first-measure | 44.23 | 231.7 | 0.00 | 0 | 0/12 |
| report-Q14-8 | first-check | 44.89 | 225.2 | 0.00 | 0 | 0/12 |
| report-Q11-8 | v47 | 10.17 | 48.5 | 0.00 | 0 | 0/12 |
| report-Q11-8 | DuckDB | 14.75 | 73.1 | 0.00 | 0 | 0/12 |
| report-Q11-8 | first-measure | 10.09 | 47.6 | 0.00 | 0 | 0/12 |
| report-Q11-8 | first-check | 10.65 | 49.0 | 0.00 | 0 | 0/12 |
| report-Q9-8 | v47 | 25.68 | 130.0 | 0.00 | 0 | 0/12 |
| report-Q9-8 | DuckDB | 31.87 | 202.3 | 0.00 | 0 | 0/12 |
| report-Q9-8 | first-measure | 26.23 | 129.7 | 0.00 | 0 | 0/12 |
| report-Q9-8 | first-check | 26.64 | 131.1 | 0.00 | 0 | 0/12 |
| degree-single | v47 | 17.83 | 110.8 | 0.00 | 0 | 0/12 |
| degree-single | DuckDB | 17.07 | 104.9 | 0.00 | 0 | 0/12 |
| degree-single | first-measure | 15.46 | 93.8 | 0.00 | 0 | 0/12 |
| degree-single | first-check | 14.96 | 95.2 | 0.00 | 0 | 0/12 |
| degree-paired | v47 | 19.09 | 113.9 | 0.00 | 0 | 0/12 |
| degree-paired | DuckDB | 17.11 | 109.4 | 0.00 | 0 | 0/12 |
| degree-paired | first-measure | 18.62 | 117.3 | 0.00 | 0 | 0/12 |
| degree-paired | first-check | 17.81 | 111.6 | 0.00 | 0 | 0/12 |
| degree-unique | v47 | 24.82 | 153.9 | 0.00 | 0 | 0/12 |
| degree-unique | DuckDB | 30.97 | 201.0 | 0.00 | 0 | 0/12 |
| degree-unique | first-measure | 24.42 | 155.8 | 0.00 | 0 | 0/12 |
| degree-unique | first-check | 24.34 | 155.7 | 0.00 | 0 | 0/12 |
| degree-common | v47 | 12.33 | 80.1 | 0.00 | 0 | 0/12 |
| degree-common | DuckDB | 16.51 | 100.0 | 0.00 | 0 | 0/12 |
| degree-common | first-measure | 13.35 | 85.5 | 0.00 | 0 | 0/12 |
| degree-common | first-check | 11.56 | 73.6 | 0.00 | 0 | 0/12 |
| distinct-one | v47 | 22.89 | 147.5 | 0.00 | 0 | 0/12 |
| distinct-one | DuckDB | 29.82 | 199.2 | 0.00 | 0 | 3/12 |
| distinct-one | first-measure | 25.12 | 156.6 | 0.00 | 0 | 0/12 |
| distinct-one | first-check | 23.81 | 144.1 | 0.00 | 0 | 0/12 |
| distinct-sparse | v47 | 5.91 | 32.6 | 0.00 | 0 | 0/12 |
| distinct-sparse | DuckDB | 5.99 | 30.6 | 0.00 | 0 | 2/12 |
| distinct-sparse | first-measure | 5.56 | 31.3 | 0.00 | 0 | 0/12 |
| distinct-sparse | first-check | 5.41 | 31.6 | 0.00 | 0 | 0/12 |
| distinct-hot | v47 | 9.60 | 57.4 | 0.00 | 0 | 0/12 |
| distinct-hot | DuckDB | 18.34 | 121.8 | 0.00 | 0 | 3/12 |
| distinct-hot | first-measure | 9.86 | 57.9 | 0.00 | 0 | 0/12 |
| distinct-hot | first-check | 10.09 | 58.8 | 0.00 | 0 | 0/12 |
| distinct-wide | v47 | 10.58 | 56.6 | 0.00 | 0 | 0/12 |
| distinct-wide | DuckDB | 20.68 | 123.4 | 0.00 | 0 | 4/12 |
| distinct-wide | first-measure | 12.56 | 67.3 | 0.00 | 0 | 0/12 |
| distinct-wide | first-check | 12.12 | 66.8 | 0.00 | 0 | 0/12 |
| pairs-taxi | v47 | 185.80 | 1208.1 | 0.00 | 0 | 0/12 |
| pairs-taxi | DuckDB | 106.94 | 809.2 | 0.00 | 0 | 0/12 |
| pairs-taxi | first-measure | 186.98 | 1189.8 | 0.00 | 0 | 0/12 |
| pairs-taxi | first-check | 175.60 | 1127.8 | 0.00 | 0 | 0/12 |
| pairs-shuffled | v47 | 21.41 | 120.9 | 0.00 | 0 | 0/12 |
| pairs-shuffled | DuckDB | 28.58 | 200.1 | 0.00 | 0 | 0/12 |
| pairs-shuffled | first-measure | 20.96 | 121.9 | 0.00 | 0 | 0/12 |
| pairs-shuffled | first-check | 21.06 | 122.7 | 0.00 | 0 | 0/12 |
| mix-high | v47 | 15.86 | 92.4 | 0.00 | 0 | 0/12 |
| mix-high | DuckDB | 11.01 | 63.4 | 0.00 | 0 | 0/12 |
| mix-high | first-measure | 15.84 | 93.3 | 0.00 | 0 | 0/12 |
| mix-high | first-check | 15.54 | 89.4 | 0.00 | 0 | 0/12 |
| mix-low | v47 | 15.05 | 86.9 | 0.00 | 0 | 0/12 |
| mix-low | DuckDB | 10.98 | 62.9 | 0.00 | 0 | 0/12 |
| mix-low | first-measure | 15.32 | 89.0 | 0.00 | 0 | 0/12 |
| mix-low | first-check | 15.07 | 89.0 | 0.00 | 0 | 0/12 |
| report-Q15-8 | v47 | 48.33 | 253.2 | 0.00 | 0 | 0/12 |
| report-Q15-8 | DuckDB | 59.26 | 381.1 | 0.00 | 0 | 0/12 |
| report-Q15-8 | first-measure | 48.42 | 245.0 | 0.00 | 0 | 0/12 |
| report-Q15-8 | first-check | 48.16 | 248.4 | 0.00 | 0 | 0/12 |

[first48-a](first48-a-stats.csv)
