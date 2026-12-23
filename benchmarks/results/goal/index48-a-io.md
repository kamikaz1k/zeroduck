### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q9-100 | v47 | 222.28 | 1493.8 | 0.00 | 0 | 0/12 |
| report-Q9-100 | DuckDB | 410.60 | 3149.2 | 0.00 | 0 | 0/12 |
| report-Q9-100 | reduce-index | 195.35 | 1303.3 | 0.00 | 0 | 0/12 |
| report-Q9-100 | reduce-offset | 225.48 | 1554.4 | 0.00 | 0 | 0/12 |
| report-Q11-100 | v47 | 52.85 | 376.3 | 0.00 | 0 | 0/12 |
| report-Q11-100 | DuckDB | 135.31 | 1021.1 | 0.00 | 0 | 0/12 |
| report-Q11-100 | reduce-index | 51.99 | 376.3 | 0.00 | 0 | 0/12 |
| report-Q11-100 | reduce-offset | 52.43 | 377.5 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v47 | 531.23 | 3829.0 | 0.00 | 0 | 1/12 |
| report-Q14-100 | DuckDB | 1090.36 | 8398.5 | 3.84 | 0 | 11/12 |
| report-Q14-100 | reduce-index | 553.63 | 4116.9 | 0.00 | 0 | 0/12 |
| report-Q14-100 | reduce-offset | 741.69 | 5444.9 | 0.00 | 0 | 2/12 |
| report-Q9-8 | v47 | 32.23 | 158.0 | 0.00 | 0 | 1/12 |
| report-Q9-8 | DuckDB | 39.17 | 241.4 | 0.00 | 0 | 0/12 |
| report-Q9-8 | reduce-index | 34.63 | 169.8 | 0.00 | 0 | 0/12 |
| report-Q9-8 | reduce-offset | 33.76 | 174.7 | 0.00 | 0 | 0/12 |
| report-Q11-8 | v47 | 10.52 | 51.3 | 0.00 | 0 | 0/12 |
| report-Q11-8 | DuckDB | 15.72 | 84.2 | 0.00 | 0 | 0/12 |
| report-Q11-8 | reduce-index | 11.15 | 51.2 | 0.00 | 0 | 0/12 |
| report-Q11-8 | reduce-offset | 11.42 | 56.3 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v47 | 44.93 | 246.6 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 76.47 | 522.2 | 0.00 | 0 | 0/12 |
| report-Q14-8 | reduce-index | 47.12 | 239.3 | 0.00 | 0 | 0/12 |
| report-Q14-8 | reduce-offset | 45.58 | 234.1 | 0.00 | 0 | 0/12 |
| pairs-runs | v47 | 8.35 | 47.6 | 0.00 | 0 | 0/12 |
| pairs-runs | DuckDB | 18.32 | 116.8 | 0.00 | 0 | 0/12 |
| pairs-runs | reduce-index | 7.61 | 43.8 | 0.00 | 0 | 0/12 |
| pairs-runs | reduce-offset | 8.09 | 46.9 | 0.00 | 0 | 0/12 |
| pairs-shuffled | v47 | 22.10 | 128.0 | 0.00 | 0 | 0/12 |
| pairs-shuffled | DuckDB | 29.36 | 204.6 | 0.00 | 0 | 0/12 |
| pairs-shuffled | reduce-index | 19.62 | 117.3 | 0.00 | 0 | 0/12 |
| pairs-shuffled | reduce-offset | 20.67 | 120.8 | 0.00 | 0 | 0/12 |
| pairs-taxi | v47 | 197.99 | 1279.1 | 0.00 | 0 | 0/12 |
| pairs-taxi | DuckDB | 117.15 | 895.9 | 0.00 | 0 | 0/12 |
| pairs-taxi | reduce-index | 184.70 | 1199.2 | 0.00 | 0 | 0/12 |
| pairs-taxi | reduce-offset | 224.53 | 1480.3 | 0.00 | 0 | 0/12 |
| pairs-quantity | v47 | 830.99 | 6240.8 | 0.00 | 0 | 0/12 |
| pairs-quantity | DuckDB | 996.84 | 7726.1 | 0.00 | 0 | 0/12 |
| pairs-quantity | reduce-index | 837.06 | 6286.6 | 0.00 | 0 | 0/12 |
| pairs-quantity | reduce-offset | 915.55 | 6828.3 | 0.00 | 0 | 0/12 |
| pairs-regions | v47 | 25.26 | 128.8 | 0.00 | 0 | 0/12 |
| pairs-regions | DuckDB | 22.05 | 143.3 | 0.00 | 0 | 0/12 |
| pairs-regions | reduce-index | 25.27 | 128.6 | 0.00 | 0 | 0/12 |
| pairs-regions | reduce-offset | 24.71 | 124.7 | 0.00 | 0 | 0/12 |
| pairs-engine | v47 | 21.60 | 121.4 | 0.00 | 0 | 0/12 |
| pairs-engine | DuckDB | 37.19 | 235.2 | 0.00 | 0 | 0/12 |
| pairs-engine | reduce-index | 18.70 | 108.2 | 0.00 | 0 | 0/12 |
| pairs-engine | reduce-offset | 21.53 | 120.9 | 0.00 | 0 | 0/12 |
| pairs-counter | v47 | 25.48 | 122.8 | 0.00 | 0 | 0/12 |
| pairs-counter | DuckDB | 45.72 | 260.0 | 0.00 | 0 | 0/12 |
| pairs-counter | reduce-index | 28.84 | 155.9 | 0.00 | 0 | 0/12 |
| pairs-counter | reduce-offset | 23.16 | 132.1 | 0.00 | 0 | 0/12 |
| pairs-refresh | v47 | 133.29 | 731.9 | 0.00 | 0 | 0/12 |
| pairs-refresh | DuckDB | 77.25 | 484.2 | 0.00 | 0 | 0/12 |
| pairs-refresh | reduce-index | 89.22 | 559.8 | 0.00 | 0 | 0/12 |
| pairs-refresh | reduce-offset | 79.20 | 443.2 | 0.00 | 0 | 0/12 |
| distinct-wide | v47 | 17.81 | 99.2 | 0.00 | 0 | 0/12 |
| distinct-wide | DuckDB | 26.82 | 168.7 | 0.01 | 0 | 6/12 |
| distinct-wide | reduce-index | 14.31 | 89.0 | 0.00 | 0 | 0/12 |
| distinct-wide | reduce-offset | 14.35 | 85.1 | 0.00 | 0 | 0/12 |
| distinct-sparse | v47 | 8.16 | 52.4 | 0.00 | 0 | 0/12 |
| distinct-sparse | DuckDB | 7.77 | 39.0 | 0.00 | 0 | 2/12 |
| distinct-sparse | reduce-index | 8.42 | 48.0 | 0.00 | 0 | 0/12 |
| distinct-sparse | reduce-offset | 7.19 | 40.1 | 0.00 | 0 | 0/12 |
| distinct-hot | v47 | 9.96 | 57.9 | 0.00 | 0 | 0/12 |
| distinct-hot | DuckDB | 20.56 | 125.1 | 0.00 | 0 | 3/12 |
| distinct-hot | reduce-index | 9.28 | 53.0 | 0.00 | 0 | 0/12 |
| distinct-hot | reduce-offset | 10.23 | 59.3 | 0.00 | 0 | 0/12 |
| users8 | v47 | 10.27 | 54.0 | 0.00 | 0 | 0/12 |
| users8 | DuckDB | 28.25 | 159.6 | 0.00 | 0 | 0/12 |
| users8 | reduce-index | 11.06 | 59.3 | 0.00 | 0 | 0/12 |
| users8 | reduce-offset | 10.34 | 57.6 | 0.00 | 0 | 0/12 |
| distinct-one | v47 | 24.72 | 155.9 | 0.00 | 0 | 0/12 |
| distinct-one | DuckDB | 30.95 | 203.9 | 0.00 | 0 | 5/12 |
| distinct-one | reduce-index | 27.29 | 170.0 | 0.00 | 0 | 0/12 |
| distinct-one | reduce-offset | 25.41 | 161.4 | 0.00 | 0 | 0/12 |
| report-Q15-8 | v47 | 153.40 | 1048.9 | 0.00 | 0 | 0/12 |
| report-Q15-8 | DuckDB | 204.31 | 1358.8 | 0.00 | 0 | 0/12 |
| report-Q15-8 | reduce-index | 174.05 | 1111.5 | 0.00 | 0 | 0/12 |
| report-Q15-8 | reduce-offset | 139.09 | 719.0 | 0.00 | 0 | 0/12 |

[index48-a](index48-a-stats.csv)
