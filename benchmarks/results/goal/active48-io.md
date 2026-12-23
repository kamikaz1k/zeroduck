### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q9-100 | v47 | 217.43 | 1470.8 | 0.00 | 0 | 0/24 |
| report-Q9-100 | DuckDB | 434.86 | 3332.4 | 0.00 | 0 | 0/24 |
| report-Q9-100 | active-cache | 232.12 | 1540.8 | 0.00 | 0 | 0/24 |
| report-Q9-100 | active-span | 213.14 | 1425.6 | 0.00 | 0 | 0/24 |
| report-Q11-100 | v47 | 59.33 | 425.4 | 0.00 | 0 | 0/24 |
| report-Q11-100 | DuckDB | 154.11 | 1169.4 | 0.00 | 0 | 2/24 |
| report-Q11-100 | active-cache | 61.40 | 421.7 | 0.00 | 0 | 0/24 |
| report-Q11-100 | active-span | 62.91 | 452.2 | 0.00 | 0 | 0/24 |
| report-Q14-100 | v47 | 420.14 | 3092.5 | 0.00 | 0 | 0/24 |
| report-Q14-100 | DuckDB | 975.91 | 7559.6 | 2.12 | 0 | 13/24 |
| report-Q14-100 | active-cache | 408.03 | 2960.0 | 0.00 | 0 | 0/24 |
| report-Q14-100 | active-span | 418.84 | 3034.0 | 0.00 | 0 | 0/24 |
| report-Q9-8 | v47 | 25.40 | 129.9 | 0.00 | 0 | 0/24 |
| report-Q9-8 | DuckDB | 33.09 | 205.4 | 0.00 | 0 | 0/24 |
| report-Q9-8 | active-cache | 25.88 | 127.8 | 0.00 | 0 | 0/24 |
| report-Q9-8 | active-span | 25.39 | 128.9 | 0.00 | 0 | 0/24 |
| report-Q11-8 | v47 | 9.12 | 44.2 | 0.00 | 0 | 0/24 |
| report-Q11-8 | DuckDB | 13.75 | 70.9 | 0.00 | 0 | 0/24 |
| report-Q11-8 | active-cache | 9.14 | 44.7 | 0.00 | 0 | 0/24 |
| report-Q11-8 | active-span | 9.48 | 45.4 | 0.00 | 0 | 0/24 |
| report-Q14-8 | v47 | 45.45 | 236.3 | 0.00 | 0 | 0/24 |
| report-Q14-8 | DuckDB | 74.03 | 500.7 | 0.00 | 0 | 0/24 |
| report-Q14-8 | active-cache | 45.05 | 237.8 | 0.00 | 0 | 0/24 |
| report-Q14-8 | active-span | 44.74 | 230.7 | 0.00 | 0 | 0/24 |
| pairs-runs | v47 | 8.14 | 47.2 | 0.00 | 0 | 0/24 |
| pairs-runs | DuckDB | 17.54 | 114.0 | 0.00 | 0 | 0/24 |
| pairs-runs | active-cache | 7.77 | 43.6 | 0.00 | 0 | 0/24 |
| pairs-runs | active-span | 7.82 | 44.7 | 0.00 | 0 | 0/24 |
| pairs-shuffled | v47 | 21.86 | 124.4 | 0.00 | 0 | 0/24 |
| pairs-shuffled | DuckDB | 30.34 | 206.6 | 0.00 | 0 | 0/24 |
| pairs-shuffled | active-cache | 19.08 | 110.7 | 0.00 | 0 | 0/24 |
| pairs-shuffled | active-span | 19.26 | 112.9 | 0.00 | 0 | 0/24 |
| pairs-taxi | v47 | 167.57 | 1055.4 | 0.00 | 0 | 0/24 |
| pairs-taxi | DuckDB | 98.67 | 745.0 | 0.00 | 0 | 0/24 |
| pairs-taxi | active-cache | 87.57 | 583.9 | 0.00 | 0 | 0/24 |
| pairs-taxi | active-span | 86.62 | 581.4 | 0.00 | 0 | 0/24 |
| pairs-quantity | v47 | 591.08 | 4400.0 | 0.00 | 0 | 0/24 |
| pairs-quantity | DuckDB | 566.92 | 4448.6 | 0.00 | 0 | 0/24 |
| pairs-quantity | active-cache | 644.05 | 4791.6 | 0.00 | 0 | 0/24 |
| pairs-quantity | active-span | 626.16 | 4611.2 | 0.00 | 0 | 0/24 |
| pairs-regions | v47 | 21.60 | 102.9 | 0.00 | 0 | 0/24 |
| pairs-regions | DuckDB | 17.55 | 113.8 | 0.00 | 0 | 0/24 |
| pairs-regions | active-cache | 18.96 | 90.4 | 0.00 | 0 | 0/24 |
| pairs-regions | active-span | 18.43 | 90.2 | 0.00 | 0 | 0/24 |
| pairs-engine | v47 | 19.73 | 112.1 | 0.00 | 0 | 0/24 |
| pairs-engine | DuckDB | 37.10 | 227.2 | 0.00 | 0 | 0/24 |
| pairs-engine | active-cache | 18.75 | 108.2 | 0.00 | 0 | 0/24 |
| pairs-engine | active-span | 18.74 | 107.0 | 0.00 | 0 | 0/24 |
| pairs-counter | v47 | 15.50 | 83.5 | 0.00 | 0 | 0/24 |
| pairs-counter | DuckDB | 33.26 | 203.5 | 0.00 | 0 | 0/24 |
| pairs-counter | active-cache | 16.13 | 85.1 | 0.00 | 0 | 0/24 |
| pairs-counter | active-span | 15.90 | 84.9 | 0.00 | 0 | 0/24 |
| pairs-refresh | v47 | 24.70 | 139.7 | 0.00 | 0 | 0/24 |
| pairs-refresh | DuckDB | 36.13 | 220.5 | 0.00 | 0 | 0/24 |
| pairs-refresh | active-cache | 19.12 | 112.0 | 0.00 | 0 | 0/24 |
| pairs-refresh | active-span | 19.25 | 111.9 | 0.00 | 0 | 0/24 |
| distinct-wide | v47 | 10.96 | 65.7 | 0.00 | 0 | 0/24 |
| distinct-wide | DuckDB | 17.07 | 107.1 | 0.00 | 0 | 0/24 |
| distinct-wide | active-cache | 9.07 | 52.1 | 0.00 | 0 | 0/24 |
| distinct-wide | active-span | 8.44 | 47.1 | 0.00 | 0 | 0/24 |
| distinct-sparse | v47 | 6.10 | 34.5 | 0.00 | 0 | 0/24 |
| distinct-sparse | DuckDB | 6.62 | 32.9 | 0.00 | 0 | 0/24 |
| distinct-sparse | active-cache | 5.76 | 33.4 | 0.00 | 0 | 0/24 |
| distinct-sparse | active-span | 6.08 | 34.8 | 0.00 | 0 | 0/24 |
| distinct-hot | v47 | 9.01 | 52.1 | 0.00 | 0 | 0/24 |
| distinct-hot | DuckDB | 17.23 | 110.7 | 0.00 | 0 | 0/24 |
| distinct-hot | active-cache | 8.93 | 50.8 | 0.00 | 0 | 0/24 |
| distinct-hot | active-span | 9.01 | 52.1 | 0.00 | 0 | 0/24 |
| users8 | v47 | 9.34 | 51.4 | 0.00 | 0 | 0/24 |
| users8 | DuckDB | 24.64 | 151.5 | 0.00 | 0 | 0/24 |
| users8 | active-cache | 9.55 | 53.1 | 0.00 | 0 | 0/24 |
| users8 | active-span | 9.64 | 52.2 | 0.00 | 0 | 0/24 |
| distinct-one | v47 | 23.28 | 147.3 | 0.00 | 0 | 0/24 |
| distinct-one | DuckDB | 27.99 | 184.9 | 0.00 | 0 | 0/24 |
| distinct-one | active-cache | 24.38 | 151.3 | 0.00 | 0 | 0/24 |
| distinct-one | active-span | 23.32 | 149.0 | 0.00 | 0 | 0/24 |
| report-Q15-8 | v47 | 48.45 | 254.0 | 0.00 | 0 | 0/24 |
| report-Q15-8 | DuckDB | 60.73 | 399.8 | 0.00 | 0 | 0/24 |
| report-Q15-8 | active-cache | 49.76 | 257.8 | 0.00 | 0 | 0/24 |
| report-Q15-8 | active-span | 48.55 | 252.2 | 0.00 | 0 | 0/24 |

[active48-a](active48-a-stats.csv) · [active48-b](active48-b-stats.csv)
