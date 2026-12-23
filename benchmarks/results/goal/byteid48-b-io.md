### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | v47 | 26.27 | 122.4 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | DuckDB | 53.49 | 214.9 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | id-full | 25.39 | 121.6 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | id-refs | 26.18 | 123.1 | 0.00 | 0 | 0/12 |
| composite-hot | v47 | 6.00 | 39.1 | 0.00 | 0 | 0/12 |
| composite-hot | DuckDB | 7.48 | 38.4 | 0.00 | 0 | 0/12 |
| composite-hot | id-full | 5.94 | 39.4 | 0.00 | 0 | 0/12 |
| composite-hot | id-refs | 5.90 | 38.8 | 0.00 | 0 | 0/12 |
| composite-sparse | v47 | 4.99 | 30.1 | 0.00 | 0 | 0/12 |
| composite-sparse | DuckDB | 6.19 | 29.2 | 0.00 | 0 | 0/12 |
| composite-sparse | id-full | 5.25 | 30.4 | 0.00 | 0 | 0/12 |
| composite-sparse | id-refs | 4.92 | 29.4 | 0.00 | 0 | 0/12 |
| composite-wide | v47 | 29.48 | 178.7 | 0.00 | 0 | 0/12 |
| composite-wide | DuckDB | 23.23 | 144.5 | 0.00 | 0 | 0/12 |
| composite-wide | id-full | 33.31 | 212.1 | 0.00 | 0 | 0/12 |
| composite-wide | id-refs | 27.62 | 160.9 | 0.00 | 0 | 0/12 |
| composite-one | v47 | 18.26 | 117.6 | 0.00 | 0 | 0/12 |
| composite-one | DuckDB | 18.01 | 116.3 | 0.00 | 0 | 0/12 |
| composite-one | id-full | 19.75 | 126.2 | 0.00 | 0 | 0/12 |
| composite-one | id-refs | 18.67 | 124.9 | 0.00 | 0 | 0/12 |
| mix-many | v47 | 17.22 | 102.5 | 0.00 | 0 | 0/12 |
| mix-many | DuckDB | 12.04 | 67.8 | 0.00 | 0 | 0/12 |
| mix-many | id-full | 16.81 | 103.9 | 0.00 | 0 | 0/12 |
| mix-many | id-refs | 17.34 | 106.3 | 0.00 | 0 | 0/12 |
| mix-both | v47 | 14.84 | 85.9 | 0.00 | 0 | 0/12 |
| mix-both | DuckDB | 9.84 | 56.7 | 0.00 | 0 | 0/12 |
| mix-both | id-full | 14.69 | 87.2 | 0.00 | 0 | 0/12 |
| mix-both | id-refs | 14.86 | 87.4 | 0.00 | 0 | 0/12 |
| mix-long | v47 | 15.75 | 92.2 | 0.00 | 0 | 0/12 |
| mix-long | DuckDB | 15.65 | 95.4 | 0.00 | 0 | 0/12 |
| mix-long | id-full | 15.28 | 90.3 | 0.00 | 0 | 0/12 |
| mix-long | id-refs | 16.10 | 97.3 | 0.00 | 0 | 0/12 |
| mix-dense | v47 | 11.09 | 73.2 | 0.00 | 0 | 0/12 |
| mix-dense | DuckDB | 6.08 | 27.1 | 0.00 | 0 | 0/12 |
| mix-dense | id-full | 11.47 | 72.5 | 0.00 | 0 | 0/12 |
| mix-dense | id-refs | 11.05 | 68.7 | 0.00 | 0 | 0/12 |
| report-Q15-8 | v47 | 45.91 | 235.1 | 0.00 | 0 | 0/12 |
| report-Q15-8 | DuckDB | 58.84 | 383.2 | 0.00 | 0 | 0/12 |
| report-Q15-8 | id-full | 46.52 | 241.7 | 0.00 | 0 | 0/12 |
| report-Q15-8 | id-refs | 46.76 | 240.5 | 0.00 | 0 | 0/12 |
| mix-low | v47 | 15.08 | 90.0 | 0.00 | 0 | 0/12 |
| mix-low | DuckDB | 10.46 | 60.5 | 0.00 | 0 | 0/12 |
| mix-low | id-full | 15.21 | 88.3 | 0.00 | 0 | 0/12 |
| mix-low | id-refs | 14.79 | 87.8 | 0.00 | 0 | 0/12 |
| mix-high | v47 | 15.43 | 89.5 | 0.00 | 0 | 0/12 |
| mix-high | DuckDB | 11.63 | 64.9 | 0.00 | 0 | 0/12 |
| mix-high | id-full | 15.87 | 97.2 | 0.00 | 0 | 0/12 |
| mix-high | id-refs | 16.12 | 94.2 | 0.00 | 0 | 0/12 |
| pairs-shuffled | v47 | 20.41 | 120.8 | 0.00 | 0 | 0/12 |
| pairs-shuffled | DuckDB | 29.32 | 204.5 | 0.00 | 0 | 0/12 |
| pairs-shuffled | id-full | 20.24 | 120.2 | 0.00 | 0 | 0/12 |
| pairs-shuffled | id-refs | 21.28 | 129.2 | 0.00 | 0 | 0/12 |
| pairs-taxi | v47 | 176.40 | 1114.3 | 0.00 | 0 | 0/12 |
| pairs-taxi | DuckDB | 119.69 | 868.4 | 0.00 | 0 | 0/12 |
| pairs-taxi | id-full | 171.90 | 1096.7 | 0.00 | 0 | 0/12 |
| pairs-taxi | id-refs | 179.06 | 1141.1 | 0.00 | 0 | 0/12 |
| distinct-wide | v47 | 8.69 | 49.7 | 0.00 | 0 | 0/12 |
| distinct-wide | DuckDB | 17.45 | 109.6 | 0.00 | 0 | 0/12 |
| distinct-wide | id-full | 10.51 | 64.5 | 0.00 | 0 | 0/12 |
| distinct-wide | id-refs | 9.09 | 51.8 | 0.00 | 0 | 0/12 |
| distinct-hot | v47 | 9.02 | 51.7 | 0.00 | 0 | 0/12 |
| distinct-hot | DuckDB | 17.30 | 111.1 | 0.00 | 0 | 0/12 |
| distinct-hot | id-full | 8.79 | 50.6 | 0.00 | 0 | 0/12 |
| distinct-hot | id-refs | 8.54 | 47.8 | 0.00 | 0 | 0/12 |
| distinct-sparse | v47 | 6.50 | 34.5 | 0.00 | 0 | 0/12 |
| distinct-sparse | DuckDB | 7.11 | 33.2 | 0.00 | 0 | 0/12 |
| distinct-sparse | id-full | 6.26 | 35.8 | 0.00 | 0 | 0/12 |
| distinct-sparse | id-refs | 6.29 | 34.6 | 0.00 | 0 | 0/12 |
| distinct-one | v47 | 21.90 | 141.7 | 0.00 | 0 | 0/12 |
| distinct-one | DuckDB | 27.77 | 195.1 | 0.00 | 0 | 0/12 |
| distinct-one | id-full | 22.43 | 144.9 | 0.00 | 0 | 0/12 |
| distinct-one | id-refs | 22.15 | 138.9 | 0.00 | 0 | 0/12 |
| degree-common | v47 | 10.43 | 68.0 | 0.00 | 0 | 0/12 |
| degree-common | DuckDB | 15.34 | 96.4 | 0.00 | 0 | 0/12 |
| degree-common | id-full | 11.09 | 73.2 | 0.00 | 0 | 0/12 |
| degree-common | id-refs | 11.39 | 75.0 | 0.00 | 0 | 0/12 |
| degree-unique | v47 | 23.58 | 154.9 | 0.00 | 0 | 0/12 |
| degree-unique | DuckDB | 26.55 | 172.5 | 0.00 | 0 | 0/12 |
| degree-unique | id-full | 22.73 | 148.5 | 0.00 | 0 | 0/12 |
| degree-unique | id-refs | 23.44 | 152.1 | 0.00 | 0 | 0/12 |
| degree-paired | v47 | 19.02 | 115.4 | 0.00 | 0 | 0/12 |
| degree-paired | DuckDB | 18.50 | 114.6 | 0.00 | 0 | 0/12 |
| degree-paired | id-full | 19.35 | 121.2 | 0.00 | 0 | 0/12 |
| degree-paired | id-refs | 18.38 | 110.0 | 0.00 | 0 | 0/12 |
| degree-single | v47 | 18.19 | 113.3 | 0.00 | 0 | 0/12 |
| degree-single | DuckDB | 17.96 | 104.2 | 0.00 | 0 | 0/12 |
| degree-single | id-full | 17.87 | 109.6 | 0.00 | 0 | 0/12 |
| degree-single | id-refs | 18.14 | 112.5 | 0.00 | 0 | 0/12 |
| report-Q9-8 | v47 | 24.39 | 125.0 | 0.00 | 0 | 0/12 |
| report-Q9-8 | DuckDB | 36.63 | 223.4 | 0.00 | 0 | 0/12 |
| report-Q9-8 | id-full | 25.55 | 129.6 | 0.00 | 0 | 0/12 |
| report-Q9-8 | id-refs | 25.56 | 125.2 | 0.00 | 0 | 0/12 |
| report-Q11-8 | v47 | 9.67 | 45.8 | 0.00 | 0 | 0/12 |
| report-Q11-8 | DuckDB | 14.54 | 77.8 | 0.00 | 0 | 0/12 |
| report-Q11-8 | id-full | 8.66 | 41.7 | 0.00 | 0 | 0/12 |
| report-Q11-8 | id-refs | 9.25 | 40.0 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v47 | 42.96 | 221.6 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 74.38 | 494.3 | 0.00 | 0 | 0/12 |
| report-Q14-8 | id-full | 43.45 | 231.0 | 0.00 | 0 | 0/12 |
| report-Q14-8 | id-refs | 43.35 | 221.4 | 0.00 | 0 | 0/12 |
| report-Q15-100 | v47 | 336.75 | 2490.6 | 0.00 | 0 | 0/12 |
| report-Q15-100 | DuckDB | 623.06 | 4747.2 | 0.00 | 0 | 0/12 |
| report-Q15-100 | id-full | 382.40 | 2843.3 | 0.00 | 0 | 0/12 |
| report-Q15-100 | id-refs | 386.88 | 2845.2 | 0.00 | 0 | 0/12 |
| report-Q11-100 | v47 | 51.00 | 362.8 | 0.00 | 0 | 0/12 |
| report-Q11-100 | DuckDB | 129.25 | 957.6 | 0.00 | 0 | 0/12 |
| report-Q11-100 | id-full | 44.32 | 313.5 | 0.00 | 0 | 0/12 |
| report-Q11-100 | id-refs | 44.85 | 322.9 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v47 | 406.72 | 2939.7 | 0.00 | 0 | 0/12 |
| report-Q14-100 | DuckDB | 922.18 | 7113.2 | 0.10 | 0 | 6/12 |
| report-Q14-100 | id-full | 372.71 | 2702.7 | 0.00 | 0 | 0/12 |
| report-Q14-100 | id-refs | 486.20 | 3576.7 | 0.00 | 0 | 0/12 |

[byteid48-b](byteid48-b-stats.csv)
