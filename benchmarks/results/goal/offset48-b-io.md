### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q6 distinct phrases | v47 | 246.17 | 1798.1 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | DuckDB | 381.78 | 2929.9 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | offset-eight | 293.43 | 2132.1 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | offset-four | 258.39 | 1847.3 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | v47 | 276.24 | 1950.0 | 0.00 | 0 | 1/12 |
| Q13 phrase ranking | DuckDB | 438.17 | 3365.3 | 0.00 | 0 | 1/12 |
| Q13 phrase ranking | offset-eight | 281.21 | 2079.8 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | offset-four | 264.64 | 1900.8 | 0.00 | 0 | 0/12 |
| degree-common | v47 | 11.99 | 73.8 | 0.00 | 0 | 0/12 |
| degree-common | DuckDB | 15.93 | 100.7 | 0.00 | 0 | 0/12 |
| degree-common | offset-eight | 10.85 | 68.9 | 0.00 | 0 | 0/12 |
| degree-common | offset-four | 12.69 | 78.1 | 0.00 | 0 | 0/12 |
| degree-single | v47 | 17.98 | 109.8 | 0.00 | 0 | 0/12 |
| degree-single | DuckDB | 17.81 | 111.9 | 0.00 | 0 | 0/12 |
| degree-single | offset-eight | 18.46 | 108.6 | 0.00 | 0 | 0/12 |
| degree-single | offset-four | 17.99 | 110.1 | 0.00 | 0 | 0/12 |
| short-collisions-exact | v47 | 2.60 | 15.6 | 0.00 | 0 | 0/12 |
| short-collisions-exact | DuckDB | 3.25 | 11.1 | 0.00 | 0 | 0/12 |
| short-collisions-exact | offset-eight | 2.62 | 15.5 | 0.00 | 0 | 0/12 |
| short-collisions-exact | offset-four | 2.57 | 15.5 | 0.00 | 0 | 0/12 |
| exact-Title-8 | v47 | 136.92 | 815.6 | 0.00 | 0 | 0/12 |
| exact-Title-8 | DuckDB | 178.03 | 1163.7 | 0.00 | 0 | 0/12 |
| exact-Title-8 | offset-eight | 119.80 | 738.6 | 0.00 | 0 | 0/12 |
| exact-Title-8 | offset-four | 120.41 | 756.9 | 0.00 | 0 | 0/12 |
| exact-URL-8 | v47 | 113.67 | 680.9 | 0.00 | 0 | 0/12 |
| exact-URL-8 | DuckDB | 144.20 | 967.2 | 0.00 | 0 | 0/12 |
| exact-URL-8 | offset-eight | 122.33 | 773.6 | 0.00 | 0 | 0/12 |
| exact-URL-8 | offset-four | 105.40 | 632.5 | 0.00 | 0 | 0/12 |
| self-spread-group | v47 | 11.99 | 80.5 | 0.00 | 0 | 0/12 |
| self-spread-group | DuckDB | 18.53 | 118.9 | 0.00 | 0 | 0/12 |
| self-spread-group | offset-eight | 12.13 | 82.4 | 0.00 | 0 | 0/12 |
| self-spread-group | offset-four | 12.16 | 82.0 | 0.00 | 0 | 0/12 |
| self-hot-group | v47 | 13.17 | 92.5 | 0.00 | 0 | 0/12 |
| self-hot-group | DuckDB | 20.54 | 126.6 | 0.00 | 0 | 0/12 |
| self-hot-group | offset-eight | 13.69 | 95.6 | 0.00 | 0 | 0/12 |
| self-hot-group | offset-four | 13.27 | 93.4 | 0.00 | 0 | 0/12 |
| self-many-group | v47 | 44.10 | 308.8 | 0.00 | 0 | 0/12 |
| self-many-group | DuckDB | 41.49 | 281.5 | 0.00 | 0 | 0/12 |
| self-many-group | offset-eight | 44.70 | 314.7 | 0.00 | 0 | 0/12 |
| self-many-group | offset-four | 44.82 | 312.9 | 0.00 | 0 | 0/12 |
| self-many-exact | v47 | 28.80 | 200.7 | 0.00 | 0 | 0/12 |
| self-many-exact | DuckDB | 36.35 | 247.4 | 0.00 | 0 | 0/12 |
| self-many-exact | offset-eight | 27.89 | 196.7 | 0.00 | 0 | 0/12 |
| self-many-exact | offset-four | 27.81 | 194.7 | 0.00 | 0 | 0/12 |
| distinct-sparse | v47 | 5.67 | 33.2 | 0.00 | 0 | 0/12 |
| distinct-sparse | DuckDB | 6.17 | 30.6 | 0.00 | 0 | 0/12 |
| distinct-sparse | offset-eight | 5.73 | 33.6 | 0.00 | 0 | 0/12 |
| distinct-sparse | offset-four | 5.86 | 33.3 | 0.00 | 0 | 0/12 |
| distinct-hot | v47 | 9.32 | 53.9 | 0.00 | 0 | 0/12 |
| distinct-hot | DuckDB | 17.85 | 110.2 | 0.00 | 0 | 0/12 |
| distinct-hot | offset-eight | 9.20 | 52.8 | 0.00 | 0 | 0/12 |
| distinct-hot | offset-four | 8.98 | 51.9 | 0.00 | 0 | 0/12 |
| distinct-wide | v47 | 11.13 | 63.6 | 0.00 | 0 | 0/12 |
| distinct-wide | DuckDB | 22.55 | 141.7 | 0.00 | 0 | 0/12 |
| distinct-wide | offset-eight | 14.04 | 88.8 | 0.00 | 0 | 0/12 |
| distinct-wide | offset-four | 10.81 | 62.5 | 0.00 | 0 | 0/12 |
| distinct-one | v47 | 22.99 | 148.5 | 0.00 | 0 | 0/12 |
| distinct-one | DuckDB | 27.25 | 181.4 | 0.00 | 0 | 0/12 |
| distinct-one | offset-eight | 23.09 | 145.5 | 0.00 | 0 | 0/12 |
| distinct-one | offset-four | 22.45 | 145.0 | 0.00 | 0 | 0/12 |
| composite-wide | v47 | 34.53 | 214.9 | 0.00 | 0 | 0/12 |
| composite-wide | DuckDB | 26.43 | 161.9 | 0.00 | 0 | 0/12 |
| composite-wide | offset-eight | 37.28 | 236.4 | 0.00 | 0 | 0/12 |
| composite-wide | offset-four | 33.96 | 210.5 | 0.00 | 0 | 0/12 |
| composite-hot | v47 | 7.20 | 44.7 | 0.00 | 0 | 0/12 |
| composite-hot | DuckDB | 9.25 | 48.1 | 0.00 | 0 | 0/12 |
| composite-hot | offset-eight | 7.05 | 44.4 | 0.00 | 0 | 0/12 |
| composite-hot | offset-four | 7.07 | 42.7 | 0.00 | 0 | 0/12 |
| composite-one | v47 | 18.99 | 125.9 | 0.00 | 0 | 0/12 |
| composite-one | DuckDB | 17.92 | 112.6 | 0.00 | 0 | 0/12 |
| composite-one | offset-eight | 19.29 | 127.4 | 0.00 | 0 | 0/12 |
| composite-one | offset-four | 18.91 | 124.8 | 0.00 | 0 | 0/12 |
| composite-sparse | v47 | 5.30 | 30.5 | 0.00 | 0 | 0/12 |
| composite-sparse | DuckDB | 5.80 | 28.7 | 0.00 | 0 | 0/12 |
| composite-sparse | offset-eight | 4.88 | 28.7 | 0.00 | 0 | 0/12 |
| composite-sparse | offset-four | 5.09 | 28.8 | 0.00 | 0 | 0/12 |
| mix-both | v47 | 14.79 | 86.7 | 0.00 | 0 | 0/12 |
| mix-both | DuckDB | 9.66 | 55.2 | 0.00 | 0 | 0/12 |
| mix-both | offset-eight | 15.41 | 89.5 | 0.00 | 0 | 0/12 |
| mix-both | offset-four | 15.18 | 88.1 | 0.00 | 0 | 0/12 |
| mix-many | v47 | 16.87 | 101.4 | 0.00 | 0 | 0/12 |
| mix-many | DuckDB | 10.43 | 59.7 | 0.00 | 0 | 0/12 |
| mix-many | offset-eight | 17.55 | 102.5 | 0.00 | 0 | 0/12 |
| mix-many | offset-four | 17.73 | 105.5 | 0.00 | 0 | 0/12 |
| mix-long | v47 | 18.09 | 108.5 | 0.00 | 0 | 0/12 |
| mix-long | DuckDB | 17.34 | 100.8 | 0.00 | 0 | 0/12 |
| mix-long | offset-eight | 17.26 | 98.5 | 0.00 | 0 | 0/12 |
| mix-long | offset-four | 19.31 | 116.2 | 0.00 | 0 | 0/12 |
| mix-low | v47 | 15.06 | 88.6 | 0.00 | 0 | 0/12 |
| mix-low | DuckDB | 11.10 | 64.1 | 0.00 | 0 | 0/12 |
| mix-low | offset-eight | 15.05 | 89.1 | 0.00 | 0 | 0/12 |
| mix-low | offset-four | 16.34 | 97.7 | 0.00 | 0 | 0/12 |
| mix-dense | v47 | 10.74 | 68.1 | 0.00 | 0 | 0/12 |
| mix-dense | DuckDB | 5.57 | 26.2 | 0.00 | 0 | 0/12 |
| mix-dense | offset-eight | 10.61 | 68.7 | 0.00 | 0 | 0/12 |
| mix-dense | offset-four | 10.69 | 68.9 | 0.00 | 0 | 0/12 |
| mix-high | v47 | 16.06 | 93.5 | 0.00 | 0 | 0/12 |
| mix-high | DuckDB | 10.54 | 60.5 | 0.00 | 0 | 0/12 |
| mix-high | offset-eight | 16.11 | 93.5 | 0.00 | 0 | 0/12 |
| mix-high | offset-four | 15.80 | 91.9 | 0.00 | 0 | 0/12 |
| report-Q15-8 | v47 | 48.68 | 250.4 | 0.00 | 0 | 0/12 |
| report-Q15-8 | DuckDB | 61.90 | 406.9 | 0.00 | 0 | 0/12 |
| report-Q15-8 | offset-eight | 48.20 | 248.2 | 0.00 | 0 | 0/12 |
| report-Q15-8 | offset-four | 48.21 | 242.4 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v47 | 44.91 | 229.7 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 77.20 | 489.7 | 0.00 | 0 | 0/12 |
| report-Q14-8 | offset-eight | 44.97 | 228.1 | 0.00 | 0 | 0/12 |
| report-Q14-8 | offset-four | 44.91 | 226.5 | 0.00 | 0 | 0/12 |
| report-Q11-100 | v47 | 54.47 | 383.7 | 0.00 | 0 | 0/12 |
| report-Q11-100 | DuckDB | 133.88 | 997.2 | 0.00 | 0 | 1/12 |
| report-Q11-100 | offset-eight | 53.24 | 381.9 | 0.00 | 0 | 0/12 |
| report-Q11-100 | offset-four | 55.69 | 397.5 | 0.00 | 0 | 0/12 |
| report-Q15-100 | v47 | 359.91 | 2655.0 | 0.00 | 0 | 1/12 |
| report-Q15-100 | DuckDB | 626.77 | 4856.3 | 0.00 | 0 | 0/12 |
| report-Q15-100 | offset-eight | 383.09 | 2821.2 | 0.00 | 0 | 0/12 |
| report-Q15-100 | offset-four | 376.60 | 2795.0 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v47 | 421.23 | 3041.6 | 0.00 | 0 | 1/12 |
| report-Q14-100 | DuckDB | 978.58 | 7591.4 | 0.97 | 0 | 9/12 |
| report-Q14-100 | offset-eight | 464.76 | 3405.0 | 0.00 | 0 | 0/12 |
| report-Q14-100 | offset-four | 391.56 | 2830.8 | 0.00 | 0 | 0/12 |

[offset48-b](offset48-b-stats.csv)
