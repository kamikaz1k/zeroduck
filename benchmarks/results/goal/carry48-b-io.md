### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q15-8 | v47 | 48.33 | 242.7 | 0.00 | 0 | 0/12 |
| report-Q15-8 | DuckDB | 57.69 | 371.4 | 0.00 | 0 | 0/12 |
| report-Q15-8 | carry-plain | 47.82 | 245.6 | 0.00 | 0 | 0/12 |
| report-Q15-8 | carry-hash | 47.76 | 245.3 | 0.00 | 0 | 0/12 |
| distinct-one | v47 | 23.00 | 144.1 | 0.00 | 0 | 0/12 |
| distinct-one | DuckDB | 27.43 | 188.6 | 0.00 | 0 | 2/12 |
| distinct-one | carry-plain | 24.10 | 155.2 | 0.00 | 0 | 0/12 |
| distinct-one | carry-hash | 22.55 | 145.6 | 0.00 | 0 | 0/12 |
| users8 | v47 | 10.17 | 53.5 | 0.00 | 0 | 0/12 |
| users8 | DuckDB | 24.70 | 152.6 | 0.00 | 0 | 0/12 |
| users8 | carry-plain | 9.82 | 52.2 | 0.00 | 0 | 0/12 |
| users8 | carry-hash | 9.43 | 53.1 | 0.00 | 0 | 0/12 |
| distinct-hot | v47 | 8.85 | 51.2 | 0.00 | 0 | 0/12 |
| distinct-hot | DuckDB | 17.33 | 109.1 | 0.00 | 0 | 0/12 |
| distinct-hot | carry-plain | 9.05 | 53.8 | 0.00 | 0 | 0/12 |
| distinct-hot | carry-hash | 8.82 | 51.3 | 0.00 | 0 | 0/12 |
| distinct-sparse | v47 | 5.77 | 32.3 | 0.00 | 0 | 0/12 |
| distinct-sparse | DuckDB | 6.05 | 31.0 | 0.00 | 0 | 0/12 |
| distinct-sparse | carry-plain | 5.42 | 32.2 | 0.00 | 0 | 0/12 |
| distinct-sparse | carry-hash | 5.83 | 32.8 | 0.00 | 0 | 0/12 |
| distinct-wide | v47 | 9.04 | 51.7 | 0.00 | 0 | 0/12 |
| distinct-wide | DuckDB | 17.85 | 115.2 | 0.00 | 0 | 1/12 |
| distinct-wide | carry-plain | 8.53 | 51.3 | 0.00 | 0 | 0/12 |
| distinct-wide | carry-hash | 10.45 | 63.6 | 0.00 | 0 | 0/12 |
| pairs-refresh | v47 | 24.97 | 139.9 | 0.00 | 0 | 0/12 |
| pairs-refresh | DuckDB | 34.07 | 210.1 | 0.00 | 0 | 0/12 |
| pairs-refresh | carry-plain | 26.00 | 143.9 | 0.00 | 0 | 0/12 |
| pairs-refresh | carry-hash | 24.72 | 141.0 | 0.00 | 0 | 0/12 |
| pairs-counter | v47 | 17.70 | 91.6 | 0.00 | 0 | 0/12 |
| pairs-counter | DuckDB | 34.89 | 220.4 | 0.00 | 0 | 0/12 |
| pairs-counter | carry-plain | 18.19 | 99.3 | 0.00 | 0 | 0/12 |
| pairs-counter | carry-hash | 17.24 | 97.0 | 0.00 | 0 | 0/12 |
| pairs-engine | v47 | 22.19 | 120.6 | 0.00 | 0 | 0/12 |
| pairs-engine | DuckDB | 40.09 | 255.7 | 0.00 | 0 | 0/12 |
| pairs-engine | carry-plain | 23.71 | 127.2 | 0.00 | 0 | 0/12 |
| pairs-engine | carry-hash | 21.23 | 119.3 | 0.00 | 0 | 0/12 |
| pairs-regions | v47 | 22.73 | 113.6 | 0.00 | 0 | 0/12 |
| pairs-regions | DuckDB | 18.38 | 120.0 | 0.00 | 0 | 0/12 |
| pairs-regions | carry-plain | 22.93 | 116.4 | 0.00 | 0 | 0/12 |
| pairs-regions | carry-hash | 23.52 | 114.8 | 0.00 | 0 | 0/12 |
| pairs-quantity | v47 | 556.46 | 4085.3 | 0.00 | 0 | 0/12 |
| pairs-quantity | DuckDB | 483.07 | 3801.9 | 0.00 | 0 | 0/12 |
| pairs-quantity | carry-plain | 599.86 | 4418.9 | 0.00 | 0 | 0/12 |
| pairs-quantity | carry-hash | 560.45 | 4143.9 | 0.00 | 0 | 0/12 |
| pairs-taxi | v47 | 164.32 | 1037.4 | 0.00 | 0 | 0/12 |
| pairs-taxi | DuckDB | 94.86 | 706.5 | 0.00 | 0 | 0/12 |
| pairs-taxi | carry-plain | 178.15 | 1128.8 | 0.00 | 0 | 0/12 |
| pairs-taxi | carry-hash | 170.96 | 1077.3 | 0.00 | 0 | 0/12 |
| pairs-shuffled | v47 | 21.26 | 123.9 | 0.00 | 0 | 0/12 |
| pairs-shuffled | DuckDB | 28.17 | 196.6 | 0.00 | 0 | 0/12 |
| pairs-shuffled | carry-plain | 21.61 | 128.5 | 0.00 | 0 | 0/12 |
| pairs-shuffled | carry-hash | 21.59 | 122.3 | 0.00 | 0 | 0/12 |
| pairs-runs | v47 | 7.25 | 40.9 | 0.00 | 0 | 0/12 |
| pairs-runs | DuckDB | 15.58 | 104.9 | 0.00 | 0 | 0/12 |
| pairs-runs | carry-plain | 7.19 | 41.4 | 0.00 | 0 | 0/12 |
| pairs-runs | carry-hash | 7.31 | 41.3 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v47 | 45.05 | 238.6 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 77.85 | 524.0 | 0.00 | 0 | 1/12 |
| report-Q14-8 | carry-plain | 47.83 | 243.0 | 0.00 | 0 | 0/12 |
| report-Q14-8 | carry-hash | 45.00 | 233.9 | 0.00 | 0 | 0/12 |
| report-Q11-8 | v47 | 8.96 | 44.2 | 0.00 | 0 | 0/12 |
| report-Q11-8 | DuckDB | 12.99 | 68.4 | 0.00 | 0 | 0/12 |
| report-Q11-8 | carry-plain | 9.43 | 45.3 | 0.00 | 0 | 0/12 |
| report-Q11-8 | carry-hash | 9.29 | 45.2 | 0.00 | 0 | 0/12 |
| report-Q9-8 | v47 | 25.82 | 129.5 | 0.00 | 0 | 0/12 |
| report-Q9-8 | DuckDB | 32.95 | 199.2 | 0.00 | 0 | 0/12 |
| report-Q9-8 | carry-plain | 25.90 | 131.1 | 0.00 | 0 | 0/12 |
| report-Q9-8 | carry-hash | 25.35 | 126.2 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v47 | 381.01 | 2719.8 | 0.00 | 0 | 3/12 |
| report-Q14-100 | DuckDB | 900.85 | 6988.6 | 14.82 | 0 | 10/12 |
| report-Q14-100 | carry-plain | 400.23 | 2872.8 | 0.00 | 0 | 3/12 |
| report-Q14-100 | carry-hash | 425.52 | 3053.4 | 0.00 | 0 | 3/12 |
| report-Q11-100 | v47 | 48.74 | 348.0 | 0.00 | 0 | 0/12 |
| report-Q11-100 | DuckDB | 111.96 | 824.8 | 0.00 | 0 | 0/12 |
| report-Q11-100 | carry-plain | 49.01 | 350.5 | 0.00 | 0 | 0/12 |
| report-Q11-100 | carry-hash | 48.41 | 345.4 | 0.00 | 0 | 0/12 |
| report-Q9-100 | v47 | 205.32 | 1354.7 | 0.00 | 0 | 0/12 |
| report-Q9-100 | DuckDB | 384.69 | 2956.1 | 0.00 | 0 | 0/12 |
| report-Q9-100 | carry-plain | 213.30 | 1439.9 | 0.00 | 0 | 0/12 |
| report-Q9-100 | carry-hash | 206.81 | 1384.3 | 0.00 | 0 | 0/12 |

[carry48-b](carry48-b-stats.csv)
