### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q9-100 | DuckDB | 504.06 | 3854.8 | 0.00 | 0 | 0/12 |
| report-Q9-100 | span-adaptive | 257.50 | 1754.8 | 0.00 | 0 | 0/12 |
| report-Q9-100 | span-stream | 241.24 | 1620.2 | 0.00 | 0 | 0/12 |
| report-Q9-100 | span-stream4 | 245.66 | 1679.6 | 0.00 | 0 | 0/12 |
| report-Q9-100 | span-recent | 238.62 | 1634.4 | 0.00 | 0 | 0/12 |
| report-Q9-100 | span-int | 222.40 | 1508.8 | 0.00 | 0 | 0/12 |
| report-Q9-8 | DuckDB | 34.38 | 212.4 | 0.00 | 0 | 0/12 |
| report-Q9-8 | span-adaptive | 25.60 | 128.1 | 0.00 | 0 | 0/12 |
| report-Q9-8 | span-stream | 25.16 | 127.1 | 0.00 | 0 | 0/12 |
| report-Q9-8 | span-stream4 | 25.60 | 125.9 | 0.00 | 0 | 0/12 |
| report-Q9-8 | span-recent | 25.48 | 131.9 | 0.00 | 0 | 0/12 |
| report-Q9-8 | span-int | 25.02 | 126.3 | 0.00 | 0 | 0/12 |
| report-Q11-8 | DuckDB | 14.86 | 75.0 | 0.00 | 0 | 0/12 |
| report-Q11-8 | span-adaptive | 9.60 | 48.9 | 0.00 | 0 | 0/12 |
| report-Q11-8 | span-stream | 9.84 | 48.3 | 0.00 | 0 | 0/12 |
| report-Q11-8 | span-stream4 | 9.83 | 47.1 | 0.00 | 0 | 0/12 |
| report-Q11-8 | span-recent | 10.00 | 46.4 | 0.00 | 0 | 0/12 |
| report-Q11-8 | span-int | 10.23 | 50.3 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 85.61 | 574.9 | 0.00 | 0 | 0/12 |
| report-Q14-8 | span-adaptive | 50.63 | 276.0 | 0.00 | 0 | 0/12 |
| report-Q14-8 | span-stream | 51.17 | 279.1 | 0.00 | 0 | 0/12 |
| report-Q14-8 | span-stream4 | 50.54 | 281.6 | 0.00 | 0 | 0/12 |
| report-Q14-8 | span-recent | 49.85 | 266.8 | 0.00 | 0 | 0/12 |
| report-Q14-8 | span-int | 54.87 | 304.5 | 0.00 | 0 | 0/12 |
| pairs-shuffled | DuckDB | 31.84 | 220.3 | 0.00 | 0 | 0/12 |
| pairs-shuffled | span-adaptive | 21.43 | 127.8 | 0.00 | 0 | 0/12 |
| pairs-shuffled | span-stream | 22.77 | 137.2 | 0.00 | 0 | 0/12 |
| pairs-shuffled | span-stream4 | 25.41 | 157.0 | 0.00 | 0 | 0/12 |
| pairs-shuffled | span-recent | 21.11 | 130.1 | 0.00 | 0 | 0/12 |
| pairs-shuffled | span-int | 22.60 | 130.5 | 0.00 | 0 | 0/12 |
| pairs-runs | DuckDB | 16.78 | 112.6 | 0.00 | 0 | 0/12 |
| pairs-runs | span-adaptive | 7.91 | 45.0 | 0.00 | 0 | 0/12 |
| pairs-runs | span-stream | 7.83 | 44.2 | 0.00 | 0 | 0/12 |
| pairs-runs | span-stream4 | 7.78 | 44.6 | 0.00 | 0 | 0/12 |
| pairs-runs | span-recent | 7.73 | 44.7 | 0.00 | 0 | 0/12 |
| pairs-runs | span-int | 7.87 | 44.5 | 0.00 | 0 | 0/12 |
| pairs-refresh | DuckDB | 40.21 | 248.4 | 0.00 | 0 | 0/12 |
| pairs-refresh | span-adaptive | 23.96 | 134.3 | 0.00 | 0 | 0/12 |
| pairs-refresh | span-stream | 29.71 | 165.7 | 0.00 | 0 | 0/12 |
| pairs-refresh | span-stream4 | 28.99 | 153.7 | 0.00 | 0 | 0/12 |
| pairs-refresh | span-recent | 22.79 | 129.5 | 0.00 | 0 | 0/12 |
| pairs-refresh | span-int | 27.83 | 148.7 | 0.00 | 0 | 0/12 |
| pairs-quantity | DuckDB | 619.90 | 4866.1 | 0.00 | 0 | 0/12 |
| pairs-quantity | span-adaptive | 677.18 | 5052.0 | 0.00 | 0 | 0/12 |
| pairs-quantity | span-stream | 713.75 | 5290.8 | 0.00 | 0 | 0/12 |
| pairs-quantity | span-stream4 | 656.00 | 4773.0 | 0.00 | 0 | 0/12 |
| pairs-quantity | span-recent | 777.69 | 5845.5 | 0.00 | 0 | 0/12 |
| pairs-quantity | span-int | 680.26 | 5108.6 | 0.00 | 0 | 0/12 |
| pairs-engine | DuckDB | 45.09 | 289.4 | 0.00 | 0 | 0/12 |
| pairs-engine | span-adaptive | 23.80 | 137.8 | 0.00 | 0 | 0/12 |
| pairs-engine | span-stream | 28.47 | 145.3 | 0.00 | 0 | 0/12 |
| pairs-engine | span-stream4 | 33.92 | 189.0 | 0.00 | 0 | 0/12 |
| pairs-engine | span-recent | 27.10 | 136.1 | 0.00 | 0 | 0/12 |
| pairs-engine | span-int | 26.76 | 142.8 | 0.00 | 0 | 0/12 |
| pairs-regions | DuckDB | 18.40 | 122.3 | 0.00 | 0 | 0/12 |
| pairs-regions | span-adaptive | 19.93 | 97.6 | 0.00 | 0 | 0/12 |
| pairs-regions | span-stream | 25.32 | 115.7 | 0.00 | 0 | 0/12 |
| pairs-regions | span-stream4 | 26.83 | 123.6 | 0.00 | 0 | 0/12 |
| pairs-regions | span-recent | 19.73 | 100.3 | 0.00 | 0 | 0/12 |
| pairs-regions | span-int | 23.01 | 109.2 | 0.00 | 0 | 0/12 |
| pairs-taxi | DuckDB | 115.78 | 884.9 | 0.00 | 0 | 0/12 |
| pairs-taxi | span-adaptive | 98.34 | 656.7 | 0.00 | 0 | 0/12 |
| pairs-taxi | span-stream | 200.89 | 1322.5 | 0.00 | 0 | 0/12 |
| pairs-taxi | span-stream4 | 200.86 | 1286.3 | 0.00 | 0 | 0/12 |
| pairs-taxi | span-recent | 81.19 | 542.5 | 0.00 | 0 | 0/12 |
| pairs-taxi | span-int | 183.39 | 1144.1 | 0.00 | 0 | 0/12 |
| pairs-counter | DuckDB | 31.83 | 192.4 | 0.00 | 0 | 0/12 |
| pairs-counter | span-adaptive | 16.14 | 86.4 | 0.00 | 0 | 0/12 |
| pairs-counter | span-stream | 15.48 | 82.0 | 0.00 | 0 | 0/12 |
| pairs-counter | span-stream4 | 17.45 | 86.4 | 0.00 | 0 | 0/12 |
| pairs-counter | span-recent | 16.24 | 87.1 | 0.00 | 0 | 0/12 |
| pairs-counter | span-int | 15.53 | 84.6 | 0.00 | 0 | 0/12 |
| distinct-hot | DuckDB | 18.69 | 124.2 | 0.00 | 0 | 0/12 |
| distinct-hot | span-adaptive | 9.47 | 56.3 | 0.00 | 0 | 0/12 |
| distinct-hot | span-stream | 9.66 | 54.9 | 0.00 | 0 | 0/12 |
| distinct-hot | span-stream4 | 9.28 | 53.1 | 0.00 | 0 | 0/12 |
| distinct-hot | span-recent | 9.81 | 56.8 | 0.00 | 0 | 0/12 |
| distinct-hot | span-int | 9.81 | 53.8 | 0.00 | 0 | 0/12 |
| distinct-sparse | DuckDB | 6.45 | 31.9 | 0.00 | 0 | 1/12 |
| distinct-sparse | span-adaptive | 5.74 | 33.1 | 0.00 | 0 | 0/12 |
| distinct-sparse | span-stream | 5.77 | 33.4 | 0.00 | 0 | 0/12 |
| distinct-sparse | span-stream4 | 5.90 | 33.2 | 0.00 | 0 | 0/12 |
| distinct-sparse | span-recent | 5.84 | 33.2 | 0.00 | 0 | 0/12 |
| distinct-sparse | span-int | 5.72 | 32.9 | 0.00 | 0 | 0/12 |
| distinct-wide | DuckDB | 18.10 | 118.9 | 0.00 | 0 | 0/12 |
| distinct-wide | span-adaptive | 11.43 | 70.7 | 0.00 | 0 | 0/12 |
| distinct-wide | span-stream | 10.74 | 57.5 | 0.00 | 0 | 0/12 |
| distinct-wide | span-stream4 | 10.93 | 62.7 | 0.00 | 0 | 0/12 |
| distinct-wide | span-recent | 10.91 | 58.1 | 0.00 | 0 | 0/12 |
| distinct-wide | span-int | 10.29 | 60.0 | 0.00 | 0 | 0/12 |
| distinct-one | DuckDB | 29.16 | 197.8 | 0.00 | 0 | 5/12 |
| distinct-one | span-adaptive | 25.14 | 158.3 | 0.00 | 0 | 0/12 |
| distinct-one | span-stream | 23.83 | 154.3 | 0.00 | 0 | 0/12 |
| distinct-one | span-stream4 | 25.61 | 157.4 | 0.00 | 0 | 0/12 |
| distinct-one | span-recent | 25.73 | 162.6 | 0.00 | 0 | 0/12 |
| distinct-one | span-int | 23.99 | 152.8 | 0.00 | 0 | 0/12 |

[stream46-a](stream46-a-stats.csv)
