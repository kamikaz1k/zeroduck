### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q9-100 | v47 | 241.24 | 1650.8 | 0.00 | 0 | 0/12 |
| report-Q9-100 | DuckDB | 477.19 | 3712.6 | 0.00 | 0 | 0/12 |
| report-Q9-100 | pair-raw | 240.53 | 1611.3 | 0.00 | 0 | 0/12 |
| report-Q9-100 | pair-span | 233.10 | 1585.6 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v47 | 409.33 | 2903.1 | 0.00 | 0 | 0/12 |
| report-Q14-100 | DuckDB | 906.41 | 6977.0 | 0.00 | 0 | 2/12 |
| report-Q14-100 | pair-raw | 475.45 | 3439.7 | 0.00 | 0 | 0/12 |
| report-Q14-100 | pair-span | 408.06 | 2981.4 | 0.00 | 0 | 0/12 |
| report-Q11-100 | v47 | 55.20 | 384.2 | 0.00 | 0 | 0/12 |
| report-Q11-100 | DuckDB | 135.09 | 1024.8 | 0.00 | 0 | 0/12 |
| report-Q11-100 | pair-raw | 56.07 | 364.8 | 0.00 | 0 | 0/12 |
| report-Q11-100 | pair-span | 54.35 | 383.8 | 0.00 | 0 | 0/12 |
| report-Q9-8 | v47 | 25.61 | 129.0 | 0.00 | 0 | 0/12 |
| report-Q9-8 | DuckDB | 33.67 | 208.6 | 0.00 | 0 | 0/12 |
| report-Q9-8 | pair-raw | 25.60 | 126.3 | 0.00 | 0 | 0/12 |
| report-Q9-8 | pair-span | 25.54 | 125.5 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v47 | 44.83 | 226.9 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 76.91 | 512.0 | 0.00 | 0 | 0/12 |
| report-Q14-8 | pair-raw | 45.12 | 230.7 | 0.00 | 0 | 0/12 |
| report-Q14-8 | pair-span | 47.96 | 244.7 | 0.00 | 0 | 0/12 |
| report-Q11-8 | v47 | 9.46 | 45.6 | 0.00 | 0 | 0/12 |
| report-Q11-8 | DuckDB | 13.27 | 68.5 | 0.00 | 0 | 0/12 |
| report-Q11-8 | pair-raw | 8.87 | 43.8 | 0.00 | 0 | 0/12 |
| report-Q11-8 | pair-span | 9.38 | 45.0 | 0.00 | 0 | 0/12 |
| pairs-runs | v47 | 7.92 | 45.0 | 0.00 | 0 | 0/12 |
| pairs-runs | DuckDB | 16.90 | 114.4 | 0.00 | 0 | 0/12 |
| pairs-runs | pair-raw | 8.09 | 44.0 | 0.00 | 0 | 0/12 |
| pairs-runs | pair-span | 8.02 | 43.4 | 0.00 | 0 | 0/12 |
| pairs-shuffled | v47 | 23.10 | 136.0 | 0.00 | 0 | 0/12 |
| pairs-shuffled | DuckDB | 29.38 | 211.5 | 0.00 | 0 | 0/12 |
| pairs-shuffled | pair-raw | 22.46 | 127.6 | 0.00 | 0 | 0/12 |
| pairs-shuffled | pair-span | 22.20 | 128.9 | 0.00 | 0 | 0/12 |
| pairs-counter | v47 | 24.04 | 130.9 | 0.00 | 0 | 0/12 |
| pairs-counter | DuckDB | 45.85 | 275.1 | 0.00 | 0 | 0/12 |
| pairs-counter | pair-raw | 21.63 | 123.9 | 0.00 | 0 | 0/12 |
| pairs-counter | pair-span | 22.84 | 126.5 | 0.00 | 0 | 0/12 |
| pairs-refresh | v47 | 29.40 | 159.9 | 0.00 | 0 | 0/12 |
| pairs-refresh | DuckDB | 41.00 | 249.6 | 0.00 | 0 | 0/12 |
| pairs-refresh | pair-raw | 31.13 | 175.3 | 0.00 | 0 | 0/12 |
| pairs-refresh | pair-span | 32.14 | 170.3 | 0.00 | 0 | 0/12 |
| pairs-taxi | v47 | 227.78 | 1490.7 | 0.00 | 0 | 0/12 |
| pairs-taxi | DuckDB | 124.05 | 925.2 | 0.00 | 0 | 0/12 |
| pairs-taxi | pair-raw | 189.46 | 1192.5 | 0.00 | 0 | 0/12 |
| pairs-taxi | pair-span | 193.64 | 1274.1 | 0.00 | 0 | 0/12 |
| pairs-quantity | v47 | 566.05 | 4162.9 | 0.00 | 0 | 0/12 |
| pairs-quantity | DuckDB | 549.26 | 4309.4 | 0.00 | 0 | 0/12 |
| pairs-quantity | pair-raw | 611.22 | 4506.5 | 0.00 | 0 | 0/12 |
| pairs-quantity | pair-span | 552.34 | 4058.5 | 0.00 | 0 | 0/12 |
| distinct-wide | v47 | 14.91 | 89.4 | 0.00 | 0 | 0/12 |
| distinct-wide | DuckDB | 30.41 | 185.8 | 0.00 | 0 | 0/12 |
| distinct-wide | pair-raw | 19.11 | 102.7 | 0.00 | 0 | 0/12 |
| distinct-wide | pair-span | 16.73 | 104.4 | 0.00 | 0 | 0/12 |
| distinct-hot | v47 | 11.36 | 66.4 | 0.00 | 0 | 0/12 |
| distinct-hot | DuckDB | 22.64 | 135.8 | 0.00 | 0 | 0/12 |
| distinct-hot | pair-raw | 12.10 | 71.5 | 0.00 | 0 | 0/12 |
| distinct-hot | pair-span | 10.56 | 62.3 | 0.00 | 0 | 0/12 |

[span48-a](span48-a-stats.csv)
