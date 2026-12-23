### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q15-8 | v47 | 56.45 | 303.2 | 0.00 | 0 | 0/12 |
| report-Q15-8 | DuckDB | 65.71 | 444.2 | 0.00 | 0 | 0/12 |
| report-Q15-8 | reduce-offset | 55.76 | 313.0 | 0.00 | 0 | 0/12 |
| report-Q15-8 | reduce-index | 52.19 | 286.8 | 0.00 | 0 | 0/12 |
| distinct-one | v47 | 28.56 | 171.4 | 0.00 | 0 | 0/12 |
| distinct-one | DuckDB | 34.66 | 230.3 | 0.00 | 0 | 1/12 |
| distinct-one | reduce-offset | 27.10 | 168.2 | 0.00 | 0 | 0/12 |
| distinct-one | reduce-index | 33.56 | 195.4 | 0.00 | 0 | 0/12 |
| users8 | v47 | 9.88 | 54.5 | 0.00 | 0 | 0/12 |
| users8 | DuckDB | 24.50 | 153.7 | 0.00 | 0 | 0/12 |
| users8 | reduce-offset | 10.43 | 53.7 | 0.00 | 0 | 0/12 |
| users8 | reduce-index | 10.26 | 54.1 | 0.00 | 0 | 0/12 |
| distinct-hot | v47 | 11.33 | 62.6 | 0.00 | 0 | 0/12 |
| distinct-hot | DuckDB | 20.31 | 132.9 | 0.00 | 0 | 2/12 |
| distinct-hot | reduce-offset | 9.49 | 54.0 | 0.00 | 0 | 0/12 |
| distinct-hot | reduce-index | 10.27 | 57.2 | 0.00 | 0 | 0/12 |
| distinct-sparse | v47 | 7.27 | 40.0 | 0.00 | 0 | 0/12 |
| distinct-sparse | DuckDB | 7.51 | 39.5 | 0.00 | 0 | 1/12 |
| distinct-sparse | reduce-offset | 7.11 | 41.1 | 0.00 | 0 | 0/12 |
| distinct-sparse | reduce-index | 6.75 | 37.9 | 0.00 | 0 | 0/12 |
| distinct-wide | v47 | 11.17 | 65.7 | 0.00 | 0 | 0/12 |
| distinct-wide | DuckDB | 21.32 | 133.6 | 0.00 | 0 | 1/12 |
| distinct-wide | reduce-offset | 13.20 | 82.9 | 0.00 | 0 | 0/12 |
| distinct-wide | reduce-index | 11.24 | 66.2 | 0.00 | 0 | 0/12 |
| pairs-refresh | v47 | 32.65 | 171.1 | 0.00 | 0 | 0/12 |
| pairs-refresh | DuckDB | 39.49 | 230.6 | 0.00 | 0 | 0/12 |
| pairs-refresh | reduce-offset | 31.71 | 182.1 | 0.00 | 0 | 0/12 |
| pairs-refresh | reduce-index | 29.56 | 165.5 | 0.00 | 0 | 0/12 |
| pairs-counter | v47 | 23.92 | 132.5 | 0.00 | 0 | 0/12 |
| pairs-counter | DuckDB | 45.74 | 275.9 | 0.00 | 0 | 0/12 |
| pairs-counter | reduce-offset | 26.59 | 138.5 | 0.00 | 0 | 0/12 |
| pairs-counter | reduce-index | 28.72 | 153.5 | 0.00 | 0 | 0/12 |
| pairs-engine | v47 | 27.11 | 152.7 | 0.00 | 0 | 0/12 |
| pairs-engine | DuckDB | 42.01 | 260.7 | 0.00 | 0 | 0/12 |
| pairs-engine | reduce-offset | 23.51 | 130.7 | 0.00 | 0 | 0/12 |
| pairs-engine | reduce-index | 25.70 | 149.0 | 0.00 | 0 | 0/12 |
| pairs-regions | v47 | 27.31 | 138.3 | 0.00 | 0 | 0/12 |
| pairs-regions | DuckDB | 23.83 | 146.9 | 0.00 | 0 | 0/12 |
| pairs-regions | reduce-offset | 28.57 | 147.7 | 0.00 | 0 | 0/12 |
| pairs-regions | reduce-index | 26.59 | 133.1 | 0.00 | 0 | 0/12 |
| pairs-quantity | v47 | 709.99 | 5294.7 | 0.00 | 0 | 0/12 |
| pairs-quantity | DuckDB | 738.54 | 5760.0 | 0.00 | 0 | 0/12 |
| pairs-quantity | reduce-offset | 744.99 | 5514.6 | 0.00 | 0 | 0/12 |
| pairs-quantity | reduce-index | 707.87 | 5301.4 | 0.00 | 0 | 0/12 |
| pairs-taxi | v47 | 195.21 | 1227.2 | 0.00 | 0 | 0/12 |
| pairs-taxi | DuckDB | 111.31 | 847.3 | 0.00 | 0 | 0/12 |
| pairs-taxi | reduce-offset | 183.44 | 1176.3 | 0.00 | 0 | 0/12 |
| pairs-taxi | reduce-index | 188.24 | 1172.6 | 0.00 | 0 | 0/12 |
| pairs-shuffled | v47 | 22.82 | 132.0 | 0.00 | 0 | 0/12 |
| pairs-shuffled | DuckDB | 29.92 | 211.5 | 0.00 | 0 | 0/12 |
| pairs-shuffled | reduce-offset | 21.44 | 128.4 | 0.00 | 0 | 0/12 |
| pairs-shuffled | reduce-index | 20.34 | 122.8 | 0.00 | 0 | 0/12 |
| pairs-runs | v47 | 8.20 | 42.8 | 0.00 | 0 | 0/12 |
| pairs-runs | DuckDB | 18.04 | 118.3 | 0.00 | 0 | 0/12 |
| pairs-runs | reduce-offset | 8.27 | 45.0 | 0.00 | 0 | 0/12 |
| pairs-runs | reduce-index | 7.52 | 43.9 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v47 | 46.69 | 233.5 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 84.82 | 564.5 | 0.00 | 0 | 0/12 |
| report-Q14-8 | reduce-offset | 47.49 | 240.8 | 0.00 | 0 | 0/12 |
| report-Q14-8 | reduce-index | 50.53 | 272.7 | 0.00 | 0 | 0/12 |
| report-Q11-8 | v47 | 10.48 | 47.0 | 0.00 | 0 | 0/12 |
| report-Q11-8 | DuckDB | 13.74 | 69.3 | 0.00 | 0 | 0/12 |
| report-Q11-8 | reduce-offset | 10.09 | 47.1 | 0.00 | 0 | 0/12 |
| report-Q11-8 | reduce-index | 9.65 | 47.1 | 0.00 | 0 | 0/12 |
| report-Q9-8 | v47 | 29.50 | 148.7 | 0.00 | 0 | 0/12 |
| report-Q9-8 | DuckDB | 40.86 | 243.2 | 0.00 | 0 | 0/12 |
| report-Q9-8 | reduce-offset | 29.25 | 143.5 | 0.00 | 0 | 0/12 |
| report-Q9-8 | reduce-index | 30.21 | 152.6 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v47 | 496.21 | 3587.0 | 0.00 | 0 | 1/12 |
| report-Q14-100 | DuckDB | 1253.41 | 9767.1 | 4.04 | 0 | 7/12 |
| report-Q14-100 | reduce-offset | 493.29 | 3565.6 | 0.00 | 0 | 2/12 |
| report-Q14-100 | reduce-index | 583.48 | 4268.0 | 0.00 | 0 | 0/12 |
| report-Q11-100 | v47 | 54.22 | 381.6 | 0.00 | 0 | 0/12 |
| report-Q11-100 | DuckDB | 150.40 | 1102.4 | 0.00 | 0 | 2/12 |
| report-Q11-100 | reduce-offset | 53.27 | 380.3 | 0.00 | 0 | 0/12 |
| report-Q11-100 | reduce-index | 56.83 | 392.9 | 0.00 | 0 | 0/12 |
| report-Q9-100 | v47 | 284.38 | 1770.0 | 0.00 | 0 | 0/12 |
| report-Q9-100 | DuckDB | 595.53 | 4361.1 | 0.00 | 0 | 0/12 |
| report-Q9-100 | reduce-offset | 278.70 | 1798.8 | 0.00 | 0 | 0/12 |
| report-Q9-100 | reduce-index | 245.38 | 1660.2 | 0.00 | 0 | 0/12 |

[index48-b](index48-b-stats.csv)
