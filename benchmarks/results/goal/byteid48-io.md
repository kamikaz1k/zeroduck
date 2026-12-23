### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | v47 | 26.91 | 124.6 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | DuckDB | 54.70 | 214.9 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | id-refs | 26.68 | 122.6 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | id-full | 25.93 | 125.3 | 0.00 | 0 | 0/24 |
| report-Q14-100 | v47 | 412.26 | 2969.0 | 0.00 | 0 | 0/24 |
| report-Q14-100 | DuckDB | 944.16 | 7290.3 | 0.10 | 0 | 12/24 |
| report-Q14-100 | id-refs | 486.20 | 3576.7 | 0.00 | 0 | 0/24 |
| report-Q14-100 | id-full | 396.76 | 2870.4 | 0.00 | 0 | 0/24 |
| report-Q11-100 | v47 | 50.90 | 362.8 | 0.00 | 0 | 0/24 |
| report-Q11-100 | DuckDB | 128.91 | 949.5 | 0.00 | 0 | 0/24 |
| report-Q11-100 | id-refs | 44.52 | 320.7 | 0.00 | 0 | 0/24 |
| report-Q11-100 | id-full | 45.38 | 317.6 | 0.00 | 0 | 0/24 |
| report-Q15-100 | v47 | 361.06 | 2646.1 | 0.00 | 0 | 0/24 |
| report-Q15-100 | DuckDB | 615.75 | 4682.1 | 0.00 | 0 | 0/24 |
| report-Q15-100 | id-refs | 369.72 | 2727.6 | 0.00 | 0 | 0/24 |
| report-Q15-100 | id-full | 371.49 | 2725.9 | 0.00 | 0 | 0/24 |
| report-Q14-8 | v47 | 42.94 | 222.4 | 0.00 | 0 | 0/24 |
| report-Q14-8 | DuckDB | 74.17 | 494.3 | 0.00 | 0 | 0/24 |
| report-Q14-8 | id-refs | 42.35 | 216.6 | 0.00 | 0 | 0/24 |
| report-Q14-8 | id-full | 42.63 | 226.9 | 0.00 | 0 | 0/24 |
| report-Q11-8 | v47 | 10.01 | 46.9 | 0.00 | 0 | 0/24 |
| report-Q11-8 | DuckDB | 14.63 | 74.3 | 0.00 | 0 | 0/24 |
| report-Q11-8 | id-refs | 8.52 | 40.0 | 0.00 | 0 | 0/24 |
| report-Q11-8 | id-full | 9.11 | 40.6 | 0.00 | 0 | 0/24 |
| report-Q9-8 | v47 | 23.84 | 121.8 | 0.00 | 0 | 0/24 |
| report-Q9-8 | DuckDB | 32.91 | 200.0 | 0.00 | 0 | 0/24 |
| report-Q9-8 | id-refs | 24.42 | 123.7 | 0.00 | 0 | 0/24 |
| report-Q9-8 | id-full | 23.89 | 122.2 | 0.00 | 0 | 0/24 |
| degree-single | v47 | 18.05 | 113.0 | 0.00 | 0 | 0/24 |
| degree-single | DuckDB | 17.18 | 102.8 | 0.00 | 0 | 0/24 |
| degree-single | id-refs | 18.17 | 112.6 | 0.00 | 0 | 0/24 |
| degree-single | id-full | 17.55 | 107.3 | 0.00 | 0 | 0/24 |
| degree-paired | v47 | 19.02 | 115.4 | 0.00 | 0 | 0/24 |
| degree-paired | DuckDB | 18.94 | 114.2 | 0.00 | 0 | 0/24 |
| degree-paired | id-refs | 18.88 | 116.3 | 0.00 | 0 | 0/24 |
| degree-paired | id-full | 19.35 | 121.2 | 0.00 | 0 | 0/24 |
| degree-unique | v47 | 23.38 | 151.3 | 0.00 | 0 | 0/24 |
| degree-unique | DuckDB | 28.39 | 187.4 | 0.00 | 0 | 0/24 |
| degree-unique | id-refs | 23.23 | 149.9 | 0.00 | 0 | 0/24 |
| degree-unique | id-full | 23.10 | 151.9 | 0.00 | 0 | 0/24 |
| degree-common | v47 | 12.32 | 78.7 | 0.00 | 0 | 0/24 |
| degree-common | DuckDB | 15.50 | 96.9 | 0.00 | 0 | 0/24 |
| degree-common | id-refs | 12.14 | 79.0 | 0.00 | 0 | 0/24 |
| degree-common | id-full | 12.29 | 79.0 | 0.00 | 0 | 0/24 |
| distinct-one | v47 | 21.88 | 142.4 | 0.00 | 0 | 0/24 |
| distinct-one | DuckDB | 26.99 | 180.2 | 0.00 | 0 | 0/24 |
| distinct-one | id-refs | 21.71 | 140.7 | 0.00 | 0 | 0/24 |
| distinct-one | id-full | 21.90 | 141.8 | 0.00 | 0 | 0/24 |
| distinct-sparse | v47 | 6.45 | 34.7 | 0.00 | 0 | 0/24 |
| distinct-sparse | DuckDB | 6.87 | 33.0 | 0.00 | 0 | 0/24 |
| distinct-sparse | id-refs | 6.11 | 34.4 | 0.00 | 0 | 0/24 |
| distinct-sparse | id-full | 6.15 | 36.0 | 0.00 | 0 | 0/24 |
| distinct-hot | v47 | 9.02 | 51.9 | 0.00 | 0 | 0/24 |
| distinct-hot | DuckDB | 17.36 | 110.2 | 0.00 | 0 | 0/24 |
| distinct-hot | id-refs | 8.69 | 49.1 | 0.00 | 0 | 0/24 |
| distinct-hot | id-full | 8.79 | 51.5 | 0.00 | 0 | 0/24 |
| distinct-wide | v47 | 8.57 | 47.1 | 0.00 | 0 | 0/24 |
| distinct-wide | DuckDB | 18.01 | 109.0 | 0.00 | 0 | 0/24 |
| distinct-wide | id-refs | 10.21 | 62.2 | 0.00 | 0 | 0/24 |
| distinct-wide | id-full | 10.51 | 64.5 | 0.00 | 0 | 0/24 |
| pairs-taxi | v47 | 169.61 | 1072.3 | 0.00 | 0 | 0/24 |
| pairs-taxi | DuckDB | 120.84 | 874.6 | 0.00 | 0 | 0/24 |
| pairs-taxi | id-refs | 174.23 | 1117.3 | 0.00 | 0 | 0/24 |
| pairs-taxi | id-full | 187.20 | 1222.0 | 0.00 | 0 | 0/24 |
| pairs-shuffled | v47 | 20.29 | 120.0 | 0.00 | 0 | 0/24 |
| pairs-shuffled | DuckDB | 28.59 | 200.3 | 0.00 | 0 | 0/24 |
| pairs-shuffled | id-refs | 20.12 | 120.3 | 0.00 | 0 | 0/24 |
| pairs-shuffled | id-full | 20.06 | 117.9 | 0.00 | 0 | 0/24 |
| mix-high | v47 | 15.06 | 88.9 | 0.00 | 0 | 0/24 |
| mix-high | DuckDB | 10.99 | 62.0 | 0.00 | 0 | 0/24 |
| mix-high | id-refs | 15.35 | 90.8 | 0.00 | 0 | 0/24 |
| mix-high | id-full | 15.05 | 89.9 | 0.00 | 0 | 0/24 |
| mix-low | v47 | 15.39 | 91.7 | 0.00 | 0 | 0/24 |
| mix-low | DuckDB | 10.95 | 62.3 | 0.00 | 0 | 0/24 |
| mix-low | id-refs | 15.25 | 89.4 | 0.00 | 0 | 0/24 |
| mix-low | id-full | 15.58 | 92.1 | 0.00 | 0 | 0/24 |
| report-Q15-8 | v47 | 46.01 | 236.7 | 0.00 | 0 | 0/24 |
| report-Q15-8 | DuckDB | 59.25 | 385.6 | 0.00 | 0 | 0/24 |
| report-Q15-8 | id-refs | 45.96 | 238.4 | 0.00 | 0 | 0/24 |
| report-Q15-8 | id-full | 46.16 | 251.0 | 0.00 | 0 | 0/24 |
| mix-dense | v47 | 10.88 | 71.5 | 0.00 | 0 | 0/24 |
| mix-dense | DuckDB | 5.87 | 26.3 | 0.00 | 0 | 0/24 |
| mix-dense | id-refs | 10.72 | 68.6 | 0.00 | 0 | 0/24 |
| mix-dense | id-full | 10.79 | 69.1 | 0.00 | 0 | 0/24 |
| mix-long | v47 | 15.82 | 94.1 | 0.00 | 0 | 0/24 |
| mix-long | DuckDB | 16.40 | 96.9 | 0.00 | 0 | 0/24 |
| mix-long | id-refs | 15.95 | 93.1 | 0.00 | 0 | 0/24 |
| mix-long | id-full | 15.39 | 90.9 | 0.00 | 0 | 0/24 |
| mix-both | v47 | 15.18 | 90.1 | 0.00 | 0 | 0/24 |
| mix-both | DuckDB | 10.06 | 56.8 | 0.00 | 0 | 0/24 |
| mix-both | id-refs | 15.02 | 87.5 | 0.00 | 0 | 0/24 |
| mix-both | id-full | 14.90 | 87.8 | 0.00 | 0 | 0/24 |
| mix-many | v47 | 17.80 | 107.7 | 0.00 | 0 | 0/24 |
| mix-many | DuckDB | 12.19 | 69.3 | 0.00 | 0 | 0/24 |
| mix-many | id-refs | 18.17 | 111.7 | 0.00 | 0 | 0/24 |
| mix-many | id-full | 17.84 | 109.1 | 0.00 | 0 | 0/24 |
| composite-one | v47 | 18.54 | 121.2 | 0.00 | 0 | 0/24 |
| composite-one | DuckDB | 18.05 | 114.3 | 0.00 | 0 | 0/24 |
| composite-one | id-refs | 19.04 | 125.8 | 0.00 | 0 | 0/24 |
| composite-one | id-full | 19.43 | 122.3 | 0.00 | 0 | 0/24 |
| composite-wide | v47 | 27.32 | 161.2 | 0.00 | 0 | 0/24 |
| composite-wide | DuckDB | 19.94 | 119.6 | 0.00 | 0 | 0/24 |
| composite-wide | id-refs | 26.64 | 155.7 | 0.00 | 0 | 0/24 |
| composite-wide | id-full | 27.98 | 165.1 | 0.00 | 0 | 0/24 |
| composite-sparse | v47 | 5.02 | 29.4 | 0.00 | 0 | 0/24 |
| composite-sparse | DuckDB | 6.00 | 28.6 | 0.00 | 0 | 0/24 |
| composite-sparse | id-refs | 5.03 | 29.4 | 0.00 | 0 | 0/24 |
| composite-sparse | id-full | 5.06 | 29.8 | 0.00 | 0 | 0/24 |
| composite-hot | v47 | 5.86 | 39.0 | 0.00 | 0 | 0/24 |
| composite-hot | DuckDB | 7.38 | 38.2 | 0.00 | 0 | 0/24 |
| composite-hot | id-refs | 5.82 | 38.3 | 0.00 | 0 | 0/24 |
| composite-hot | id-full | 5.83 | 39.1 | 0.00 | 0 | 0/24 |

[byteid48-a](byteid48-a-stats.csv) · [byteid48-b](byteid48-b-stats.csv)
