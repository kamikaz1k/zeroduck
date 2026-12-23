### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | v47 | 27.58 | 129.3 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | DuckDB | 55.31 | 221.9 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | id-refs | 26.79 | 121.7 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | id-full | 27.13 | 128.2 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v47 | 468.60 | 3424.7 | 0.00 | 0 | 0/12 |
| report-Q14-100 | DuckDB | 988.23 | 7663.5 | 0.62 | 0 | 6/12 |
| report-Q14-100 | id-refs | 485.72 | 3601.8 | 0.00 | 0 | 0/12 |
| report-Q14-100 | id-full | 490.08 | 3587.8 | 0.00 | 0 | 0/12 |
| report-Q11-100 | v47 | 50.90 | 363.8 | 0.00 | 0 | 0/12 |
| report-Q11-100 | DuckDB | 128.44 | 937.0 | 0.00 | 0 | 0/12 |
| report-Q11-100 | id-refs | 44.11 | 318.4 | 0.00 | 0 | 0/12 |
| report-Q11-100 | id-full | 45.97 | 321.3 | 0.00 | 0 | 0/12 |
| report-Q15-100 | v47 | 362.66 | 2661.8 | 0.00 | 0 | 0/12 |
| report-Q15-100 | DuckDB | 595.30 | 4579.8 | 0.00 | 0 | 0/12 |
| report-Q15-100 | id-refs | 365.91 | 2662.1 | 0.00 | 0 | 0/12 |
| report-Q15-100 | id-full | 362.23 | 2670.2 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v47 | 42.86 | 224.2 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 74.17 | 493.3 | 0.00 | 0 | 0/12 |
| report-Q14-8 | id-refs | 41.65 | 213.6 | 0.00 | 0 | 0/12 |
| report-Q14-8 | id-full | 42.11 | 218.1 | 0.00 | 0 | 0/12 |
| report-Q11-8 | v47 | 10.17 | 48.6 | 0.00 | 0 | 0/12 |
| report-Q11-8 | DuckDB | 14.64 | 72.1 | 0.00 | 0 | 0/12 |
| report-Q11-8 | id-refs | 8.49 | 40.0 | 0.00 | 0 | 0/12 |
| report-Q11-8 | id-full | 9.11 | 40.6 | 0.00 | 0 | 0/12 |
| report-Q9-8 | v47 | 23.06 | 118.2 | 0.00 | 0 | 0/12 |
| report-Q9-8 | DuckDB | 31.91 | 194.6 | 0.00 | 0 | 0/12 |
| report-Q9-8 | id-refs | 23.32 | 117.9 | 0.00 | 0 | 0/12 |
| report-Q9-8 | id-full | 23.27 | 118.8 | 0.00 | 0 | 0/12 |
| degree-single | v47 | 18.01 | 112.7 | 0.00 | 0 | 0/12 |
| degree-single | DuckDB | 16.39 | 101.5 | 0.00 | 0 | 0/12 |
| degree-single | id-refs | 18.32 | 112.9 | 0.00 | 0 | 0/12 |
| degree-single | id-full | 17.38 | 107.2 | 0.00 | 0 | 0/12 |
| degree-paired | v47 | 18.98 | 116.6 | 0.00 | 0 | 0/12 |
| degree-paired | DuckDB | 20.17 | 114.1 | 0.00 | 0 | 0/12 |
| degree-paired | id-refs | 18.88 | 118.3 | 0.00 | 0 | 0/12 |
| degree-paired | id-full | 19.24 | 121.0 | 0.00 | 0 | 0/12 |
| degree-unique | v47 | 23.34 | 147.5 | 0.00 | 0 | 0/12 |
| degree-unique | DuckDB | 31.73 | 198.3 | 0.00 | 0 | 0/12 |
| degree-unique | id-refs | 23.12 | 145.8 | 0.00 | 0 | 0/12 |
| degree-unique | id-full | 24.20 | 156.0 | 0.00 | 0 | 0/12 |
| degree-common | v47 | 12.71 | 83.7 | 0.00 | 0 | 0/12 |
| degree-common | DuckDB | 15.87 | 98.3 | 0.00 | 0 | 0/12 |
| degree-common | id-refs | 12.44 | 79.4 | 0.00 | 0 | 0/12 |
| degree-common | id-full | 12.58 | 81.8 | 0.00 | 0 | 0/12 |
| distinct-one | v47 | 21.88 | 143.5 | 0.00 | 0 | 0/12 |
| distinct-one | DuckDB | 26.59 | 178.1 | 0.00 | 0 | 0/12 |
| distinct-one | id-refs | 21.62 | 142.8 | 0.00 | 0 | 0/12 |
| distinct-one | id-full | 21.35 | 139.8 | 0.00 | 0 | 0/12 |
| distinct-sparse | v47 | 6.45 | 34.7 | 0.00 | 0 | 0/12 |
| distinct-sparse | DuckDB | 6.60 | 32.5 | 0.00 | 0 | 0/12 |
| distinct-sparse | id-refs | 6.02 | 34.2 | 0.00 | 0 | 0/12 |
| distinct-sparse | id-full | 6.12 | 36.0 | 0.00 | 0 | 0/12 |
| distinct-hot | v47 | 9.04 | 52.7 | 0.00 | 0 | 0/12 |
| distinct-hot | DuckDB | 18.10 | 110.2 | 0.00 | 0 | 0/12 |
| distinct-hot | id-refs | 8.71 | 51.2 | 0.00 | 0 | 0/12 |
| distinct-hot | id-full | 8.83 | 51.5 | 0.00 | 0 | 0/12 |
| distinct-wide | v47 | 8.54 | 46.7 | 0.00 | 0 | 0/12 |
| distinct-wide | DuckDB | 18.40 | 108.0 | 0.00 | 0 | 0/12 |
| distinct-wide | id-refs | 11.61 | 73.9 | 0.00 | 0 | 0/12 |
| distinct-wide | id-full | 10.46 | 64.3 | 0.00 | 0 | 0/12 |
| pairs-taxi | v47 | 169.61 | 1072.3 | 0.00 | 0 | 0/12 |
| pairs-taxi | DuckDB | 120.84 | 881.1 | 0.00 | 0 | 0/12 |
| pairs-taxi | id-refs | 171.33 | 1103.3 | 0.00 | 0 | 0/12 |
| pairs-taxi | id-full | 192.31 | 1249.4 | 0.00 | 0 | 0/12 |
| pairs-shuffled | v47 | 20.08 | 117.6 | 0.00 | 0 | 0/12 |
| pairs-shuffled | DuckDB | 27.93 | 194.9 | 0.00 | 0 | 0/12 |
| pairs-shuffled | id-refs | 19.96 | 118.8 | 0.00 | 0 | 0/12 |
| pairs-shuffled | id-full | 19.84 | 117.4 | 0.00 | 0 | 0/12 |
| mix-high | v47 | 14.75 | 88.3 | 0.00 | 0 | 0/12 |
| mix-high | DuckDB | 10.89 | 59.3 | 0.00 | 0 | 0/12 |
| mix-high | id-refs | 14.82 | 89.4 | 0.00 | 0 | 0/12 |
| mix-high | id-full | 14.71 | 86.6 | 0.00 | 0 | 0/12 |
| mix-low | v47 | 15.51 | 96.2 | 0.00 | 0 | 0/12 |
| mix-low | DuckDB | 11.38 | 64.9 | 0.00 | 0 | 0/12 |
| mix-low | id-refs | 15.71 | 94.4 | 0.00 | 0 | 0/12 |
| mix-low | id-full | 16.02 | 98.3 | 0.00 | 0 | 0/12 |
| report-Q15-8 | v47 | 46.02 | 246.8 | 0.00 | 0 | 0/12 |
| report-Q15-8 | DuckDB | 60.37 | 385.7 | 0.00 | 0 | 0/12 |
| report-Q15-8 | id-refs | 45.41 | 236.2 | 0.00 | 0 | 0/12 |
| report-Q15-8 | id-full | 45.61 | 255.6 | 0.00 | 0 | 0/12 |
| mix-dense | v47 | 10.61 | 69.1 | 0.00 | 0 | 0/12 |
| mix-dense | DuckDB | 5.64 | 25.3 | 0.00 | 0 | 0/12 |
| mix-dense | id-refs | 10.67 | 68.2 | 0.00 | 0 | 0/12 |
| mix-dense | id-full | 10.53 | 68.4 | 0.00 | 0 | 0/12 |
| mix-long | v47 | 16.04 | 94.3 | 0.00 | 0 | 0/12 |
| mix-long | DuckDB | 17.38 | 98.7 | 0.00 | 0 | 0/12 |
| mix-long | id-refs | 15.83 | 93.0 | 0.00 | 0 | 0/12 |
| mix-long | id-full | 15.70 | 91.2 | 0.00 | 0 | 0/12 |
| mix-both | v47 | 15.42 | 91.4 | 0.00 | 0 | 0/12 |
| mix-both | DuckDB | 10.09 | 56.9 | 0.00 | 0 | 0/12 |
| mix-both | id-refs | 15.23 | 87.8 | 0.00 | 0 | 0/12 |
| mix-both | id-full | 15.32 | 90.0 | 0.00 | 0 | 0/12 |
| mix-many | v47 | 18.15 | 111.5 | 0.00 | 0 | 0/12 |
| mix-many | DuckDB | 12.47 | 70.2 | 0.00 | 0 | 0/12 |
| mix-many | id-refs | 20.34 | 124.9 | 0.00 | 0 | 0/12 |
| mix-many | id-full | 18.75 | 112.9 | 0.00 | 0 | 0/12 |
| composite-one | v47 | 19.87 | 128.0 | 0.00 | 0 | 0/12 |
| composite-one | DuckDB | 18.05 | 110.8 | 0.00 | 0 | 0/12 |
| composite-one | id-refs | 19.82 | 129.6 | 0.00 | 0 | 0/12 |
| composite-one | id-full | 18.70 | 121.0 | 0.00 | 0 | 0/12 |
| composite-wide | v47 | 24.91 | 146.2 | 0.00 | 0 | 0/12 |
| composite-wide | DuckDB | 17.89 | 108.9 | 0.00 | 0 | 0/12 |
| composite-wide | id-refs | 24.56 | 145.9 | 0.00 | 0 | 0/12 |
| composite-wide | id-full | 25.40 | 151.8 | 0.00 | 0 | 0/12 |
| composite-sparse | v47 | 5.05 | 29.1 | 0.00 | 0 | 0/12 |
| composite-sparse | DuckDB | 5.87 | 28.2 | 0.00 | 0 | 0/12 |
| composite-sparse | id-refs | 5.05 | 29.2 | 0.00 | 0 | 0/12 |
| composite-sparse | id-full | 4.97 | 29.3 | 0.00 | 0 | 0/12 |
| composite-hot | v47 | 5.64 | 37.3 | 0.00 | 0 | 0/12 |
| composite-hot | DuckDB | 7.21 | 38.2 | 0.00 | 0 | 0/12 |
| composite-hot | id-refs | 5.68 | 37.4 | 0.00 | 0 | 0/12 |
| composite-hot | id-full | 5.67 | 37.8 | 0.00 | 0 | 0/12 |

[byteid48-a](byteid48-a-stats.csv)
