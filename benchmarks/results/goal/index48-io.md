### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q9-100 | v47 | 234.30 | 1562.6 | 0.00 | 0 | 0/24 |
| report-Q9-100 | DuckDB | 442.75 | 3425.0 | 0.00 | 0 | 0/24 |
| report-Q9-100 | reduce-index | 206.28 | 1373.4 | 0.00 | 0 | 0/24 |
| report-Q9-100 | reduce-offset | 239.76 | 1638.1 | 0.00 | 0 | 0/24 |
| report-Q11-100 | v47 | 53.56 | 376.3 | 0.00 | 0 | 0/24 |
| report-Q11-100 | DuckDB | 145.56 | 1087.8 | 0.00 | 0 | 2/24 |
| report-Q11-100 | reduce-index | 53.10 | 384.6 | 0.00 | 0 | 0/24 |
| report-Q11-100 | reduce-offset | 53.01 | 380.3 | 0.00 | 0 | 0/24 |
| report-Q14-100 | v47 | 519.71 | 3728.3 | 0.00 | 0 | 2/24 |
| report-Q14-100 | DuckDB | 1154.53 | 8934.8 | 3.84 | 0 | 18/24 |
| report-Q14-100 | reduce-index | 583.48 | 4268.0 | 0.00 | 0 | 0/24 |
| report-Q14-100 | reduce-offset | 570.67 | 4238.8 | 0.00 | 0 | 4/24 |
| report-Q9-8 | v47 | 30.61 | 150.9 | 0.00 | 0 | 1/24 |
| report-Q9-8 | DuckDB | 39.30 | 242.2 | 0.00 | 0 | 0/24 |
| report-Q9-8 | reduce-index | 30.80 | 159.6 | 0.00 | 0 | 0/24 |
| report-Q9-8 | reduce-offset | 32.56 | 164.3 | 0.00 | 0 | 0/24 |
| report-Q11-8 | v47 | 10.51 | 48.4 | 0.00 | 0 | 0/24 |
| report-Q11-8 | DuckDB | 14.51 | 73.4 | 0.00 | 0 | 0/24 |
| report-Q11-8 | reduce-index | 9.93 | 48.9 | 0.00 | 0 | 0/24 |
| report-Q11-8 | reduce-offset | 10.43 | 51.9 | 0.00 | 0 | 0/24 |
| report-Q14-8 | v47 | 46.47 | 242.3 | 0.00 | 0 | 0/24 |
| report-Q14-8 | DuckDB | 81.32 | 546.4 | 0.00 | 0 | 0/24 |
| report-Q14-8 | reduce-index | 49.38 | 261.7 | 0.00 | 0 | 0/24 |
| report-Q14-8 | reduce-offset | 46.99 | 238.4 | 0.00 | 0 | 0/24 |
| pairs-runs | v47 | 8.20 | 45.8 | 0.00 | 0 | 0/24 |
| pairs-runs | DuckDB | 18.15 | 116.8 | 0.00 | 0 | 0/24 |
| pairs-runs | reduce-index | 7.52 | 43.8 | 0.00 | 0 | 0/24 |
| pairs-runs | reduce-offset | 8.13 | 46.7 | 0.00 | 0 | 0/24 |
| pairs-shuffled | v47 | 22.46 | 130.4 | 0.00 | 0 | 0/24 |
| pairs-shuffled | DuckDB | 29.61 | 209.1 | 0.00 | 0 | 0/24 |
| pairs-shuffled | reduce-index | 20.25 | 119.8 | 0.00 | 0 | 0/24 |
| pairs-shuffled | reduce-offset | 21.06 | 121.8 | 0.00 | 0 | 0/24 |
| pairs-taxi | v47 | 196.30 | 1243.6 | 0.00 | 0 | 0/24 |
| pairs-taxi | DuckDB | 111.31 | 847.4 | 0.00 | 0 | 0/24 |
| pairs-taxi | reduce-index | 186.98 | 1189.8 | 0.00 | 0 | 0/24 |
| pairs-taxi | reduce-offset | 186.76 | 1212.7 | 0.00 | 0 | 0/24 |
| pairs-quantity | v47 | 736.64 | 5449.8 | 0.00 | 0 | 0/24 |
| pairs-quantity | DuckDB | 836.28 | 6463.4 | 0.00 | 0 | 0/24 |
| pairs-quantity | reduce-index | 772.44 | 5745.8 | 0.00 | 0 | 0/24 |
| pairs-quantity | reduce-offset | 784.09 | 5804.1 | 0.00 | 0 | 0/24 |
| pairs-regions | v47 | 26.40 | 133.0 | 0.00 | 0 | 0/24 |
| pairs-regions | DuckDB | 22.53 | 146.1 | 0.00 | 0 | 0/24 |
| pairs-regions | reduce-index | 25.80 | 130.3 | 0.00 | 0 | 0/24 |
| pairs-regions | reduce-offset | 26.95 | 135.2 | 0.00 | 0 | 0/24 |
| pairs-engine | v47 | 24.66 | 137.8 | 0.00 | 0 | 0/24 |
| pairs-engine | DuckDB | 40.86 | 257.1 | 0.00 | 0 | 0/24 |
| pairs-engine | reduce-index | 21.05 | 120.2 | 0.00 | 0 | 0/24 |
| pairs-engine | reduce-offset | 23.11 | 128.4 | 0.00 | 0 | 0/24 |
| pairs-counter | v47 | 24.62 | 124.4 | 0.00 | 0 | 0/24 |
| pairs-counter | DuckDB | 45.72 | 264.3 | 0.00 | 0 | 0/24 |
| pairs-counter | reduce-index | 28.84 | 153.5 | 0.00 | 0 | 0/24 |
| pairs-counter | reduce-offset | 24.47 | 135.9 | 0.00 | 0 | 0/24 |
| pairs-refresh | v47 | 43.01 | 257.5 | 0.00 | 0 | 0/24 |
| pairs-refresh | DuckDB | 46.12 | 283.8 | 0.00 | 0 | 0/24 |
| pairs-refresh | reduce-index | 41.22 | 236.3 | 0.00 | 0 | 0/24 |
| pairs-refresh | reduce-offset | 37.54 | 209.9 | 0.00 | 0 | 0/24 |
| distinct-wide | v47 | 15.03 | 91.1 | 0.00 | 0 | 0/24 |
| distinct-wide | DuckDB | 23.49 | 146.0 | 0.00 | 0 | 7/24 |
| distinct-wide | reduce-index | 12.76 | 71.4 | 0.00 | 0 | 0/24 |
| distinct-wide | reduce-offset | 13.37 | 82.9 | 0.00 | 0 | 0/24 |
| distinct-sparse | v47 | 8.03 | 46.2 | 0.00 | 0 | 0/24 |
| distinct-sparse | DuckDB | 7.66 | 39.1 | 0.00 | 0 | 3/24 |
| distinct-sparse | reduce-index | 7.41 | 41.4 | 0.00 | 0 | 0/24 |
| distinct-sparse | reduce-offset | 7.11 | 41.1 | 0.00 | 0 | 0/24 |
| distinct-hot | v47 | 10.19 | 59.8 | 0.00 | 0 | 0/24 |
| distinct-hot | DuckDB | 20.56 | 129.9 | 0.00 | 0 | 5/24 |
| distinct-hot | reduce-index | 9.74 | 56.8 | 0.00 | 0 | 0/24 |
| distinct-hot | reduce-offset | 10.10 | 59.2 | 0.00 | 0 | 0/24 |
| users8 | v47 | 9.93 | 54.1 | 0.00 | 0 | 0/24 |
| users8 | DuckDB | 26.25 | 157.4 | 0.00 | 0 | 0/24 |
| users8 | reduce-index | 10.84 | 56.1 | 0.00 | 0 | 0/24 |
| users8 | reduce-offset | 10.34 | 55.6 | 0.00 | 0 | 0/24 |
| distinct-one | v47 | 27.39 | 165.1 | 0.00 | 0 | 0/24 |
| distinct-one | DuckDB | 33.27 | 218.9 | 0.00 | 0 | 6/24 |
| distinct-one | reduce-index | 29.07 | 181.9 | 0.00 | 0 | 0/24 |
| distinct-one | reduce-offset | 26.49 | 167.3 | 0.00 | 0 | 0/24 |
| report-Q15-8 | v47 | 84.02 | 497.1 | 0.00 | 0 | 0/24 |
| report-Q15-8 | DuckDB | 85.72 | 528.0 | 0.00 | 0 | 0/24 |
| report-Q15-8 | reduce-index | 80.55 | 451.2 | 0.00 | 0 | 0/24 |
| report-Q15-8 | reduce-offset | 81.88 | 477.3 | 0.00 | 0 | 0/24 |

[index48-a](index48-a-stats.csv) · [index48-b](index48-b-stats.csv)
