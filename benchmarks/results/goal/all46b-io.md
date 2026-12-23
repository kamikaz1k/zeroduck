### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q21 URL contains | DuckDB | 1504.31 | 11780.0 | 0.00 | 0 | 1/8 |
| Q21 URL contains | find-all | 412.30 | 3214.2 | 0.00 | 0 | 1/8 |
| Q21 URL contains | find-ends-wide | 458.30 | 3572.9 | 0.00 | 0 | 0/8 |
| Q21 URL contains | v45 | 451.90 | 3489.1 | 0.00 | 0 | 0/8 |
| search-short-abac | DuckDB | 5.82 | 28.5 | 0.00 | 0 | 0/8 |
| search-short-abac | find-all | 3.34 | 15.1 | 0.00 | 0 | 0/8 |
| search-short-abac | find-ends-wide | 3.04 | 12.7 | 0.00 | 0 | 0/8 |
| search-short-abac | v45 | 2.11 | 10.0 | 0.00 | 0 | 0/8 |
| search-short-cba | DuckDB | 10.61 | 57.9 | 0.00 | 0 | 0/8 |
| search-short-cba | find-all | 2.25 | 12.0 | 0.00 | 0 | 0/8 |
| search-short-cba | find-ends-wide | 2.15 | 11.6 | 0.00 | 0 | 0/8 |
| search-short-cba | v45 | 2.26 | 11.8 | 0.00 | 0 | 0/8 |
| search-labels-réussi | DuckDB | 12.08 | 69.9 | 0.00 | 0 | 0/8 |
| search-labels-réussi | find-all | 4.37 | 25.7 | 0.00 | 0 | 0/8 |
| search-labels-réussi | find-ends-wide | 4.23 | 25.8 | 0.00 | 0 | 0/8 |
| search-labels-réussi | v45 | 4.56 | 25.3 | 0.00 | 0 | 0/8 |
| search-labels-просмотр | DuckDB | 10.77 | 57.4 | 0.00 | 0 | 0/8 |
| search-labels-просмотр | find-all | 3.58 | 22.7 | 0.00 | 0 | 0/8 |
| search-labels-просмотр | find-ends-wide | 3.71 | 23.3 | 0.00 | 0 | 0/8 |
| search-labels-просмотр | v45 | 3.67 | 23.9 | 0.00 | 0 | 0/8 |
| search-labels-あい | DuckDB | 11.77 | 60.9 | 0.00 | 0 | 0/8 |
| search-labels-あい | find-all | 4.74 | 25.2 | 0.00 | 0 | 0/8 |
| search-labels-あい | find-ends-wide | 4.50 | 26.2 | 0.00 | 0 | 0/8 |
| search-labels-あい | v45 | 4.26 | 25.7 | 0.00 | 0 | 0/8 |
| search-labels-done | DuckDB | 21.46 | 125.2 | 0.00 | 0 | 0/8 |
| search-labels-done | find-all | 3.56 | 23.0 | 0.00 | 0 | 0/8 |
| search-labels-done | find-ends-wide | 3.56 | 22.9 | 0.00 | 0 | 0/8 |
| search-labels-done | v45 | 3.66 | 23.6 | 0.00 | 0 | 0/8 |
| search-labels-state | DuckDB | 13.53 | 78.9 | 0.00 | 0 | 0/8 |
| search-labels-state | find-all | 4.85 | 26.9 | 0.00 | 0 | 0/8 |
| search-labels-state | find-ends-wide | 4.90 | 29.0 | 0.00 | 0 | 0/8 |
| search-labels-state | v45 | 5.21 | 30.3 | 0.00 | 0 | 0/8 |
| search-labels-pending | DuckDB | 14.00 | 71.2 | 0.00 | 0 | 0/8 |
| search-labels-pending | find-all | 4.46 | 24.6 | 0.00 | 0 | 0/8 |
| search-labels-pending | find-ends-wide | 4.24 | 25.8 | 0.00 | 0 | 0/8 |
| search-labels-pending | v45 | 4.65 | 27.3 | 0.00 | 0 | 0/8 |
| search-alternating-aac | DuckDB | 64.99 | 412.2 | 0.00 | 0 | 0/8 |
| search-alternating-aac | find-all | 3.97 | 21.7 | 0.00 | 0 | 0/8 |
| search-alternating-aac | find-ends-wide | 4.21 | 22.8 | 0.00 | 0 | 0/8 |
| search-alternating-aac | v45 | 4.35 | 23.8 | 0.00 | 0 | 0/8 |
| search-alternating-baa | DuckDB | 66.78 | 412.6 | 0.00 | 0 | 0/8 |
| search-alternating-baa | find-all | 4.32 | 23.8 | 0.00 | 0 | 0/8 |
| search-alternating-baa | find-ends-wide | 28.50 | 168.1 | 0.00 | 0 | 0/8 |
| search-alternating-baa | v45 | 53.61 | 325.7 | 0.00 | 0 | 0/8 |
| search-alternating-abababac | DuckDB | 64.19 | 402.0 | 0.00 | 0 | 0/8 |
| search-alternating-abababac | find-all | 4.12 | 22.0 | 0.00 | 0 | 0/8 |
| search-alternating-abababac | find-ends-wide | 29.41 | 172.3 | 0.00 | 0 | 0/8 |
| search-alternating-abababac | v45 | 53.67 | 323.4 | 0.00 | 0 | 0/8 |
| search-alternating-abac | DuckDB | 64.89 | 398.1 | 0.00 | 0 | 0/8 |
| search-alternating-abac | find-all | 4.08 | 22.1 | 0.00 | 0 | 0/8 |
| search-alternating-abac | find-ends-wide | 28.45 | 166.7 | 0.00 | 0 | 0/8 |
| search-alternating-abac | v45 | 52.49 | 314.8 | 0.00 | 0 | 0/8 |
| find-utf8 | DuckDB | 695.30 | 4626.9 | 0.00 | 0 | 0/8 |
| find-utf8 | find-all | 71.76 | 492.2 | 0.00 | 0 | 0/8 |
| find-utf8 | find-ends-wide | 62.40 | 427.3 | 0.00 | 0 | 0/8 |
| find-utf8 | v45 | 70.15 | 482.4 | 0.00 | 0 | 0/8 |
| find-title | DuckDB | 276.06 | 1766.5 | 0.00 | 0 | 0/8 |
| find-title | find-all | 60.53 | 387.6 | 0.00 | 0 | 0/8 |
| find-title | find-ends-wide | 56.94 | 373.1 | 0.00 | 0 | 0/8 |
| find-title | v45 | 54.99 | 387.3 | 0.00 | 0 | 0/8 |
| find-encoded | DuckDB | 105.04 | 701.5 | 0.00 | 0 | 0/8 |
| find-encoded | find-all | 32.01 | 214.4 | 0.00 | 0 | 0/8 |
| find-encoded | find-ends-wide | 33.56 | 217.3 | 0.00 | 0 | 0/8 |
| find-encoded | v45 | 35.19 | 228.6 | 0.00 | 0 | 0/8 |
| find-rare | DuckDB | 122.19 | 810.1 | 0.00 | 0 | 0/8 |
| find-rare | find-all | 34.48 | 216.7 | 0.00 | 0 | 0/8 |
| find-rare | find-ends-wide | 34.44 | 214.7 | 0.00 | 0 | 0/8 |
| find-rare | v45 | 36.36 | 230.3 | 0.00 | 0 | 0/8 |
| find-common | DuckDB | 85.44 | 552.9 | 0.00 | 0 | 0/8 |
| find-common | find-all | 31.36 | 205.9 | 0.00 | 0 | 0/8 |
| find-common | find-ends-wide | 30.78 | 192.9 | 0.00 | 0 | 0/8 |
| find-common | v45 | 28.89 | 183.8 | 0.00 | 0 | 0/8 |
| find-pair | DuckDB | 164.70 | 1060.4 | 0.00 | 0 | 0/8 |
| find-pair | find-all | 35.15 | 227.0 | 0.00 | 0 | 0/8 |
| find-pair | find-ends-wide | 35.41 | 231.9 | 0.00 | 0 | 0/8 |
| find-pair | v45 | 41.64 | 266.4 | 0.00 | 0 | 0/8 |
| find-byte | DuckDB | 92.77 | 598.1 | 0.00 | 0 | 0/8 |
| find-byte | find-all | 28.32 | 173.2 | 0.00 | 0 | 0/8 |
| find-byte | find-ends-wide | 28.21 | 172.4 | 0.00 | 0 | 0/8 |
| find-byte | v45 | 27.95 | 170.1 | 0.00 | 0 | 0/8 |
| find-url | DuckDB | 114.95 | 745.4 | 0.00 | 0 | 0/8 |
| find-url | find-all | 35.56 | 223.4 | 0.00 | 0 | 0/8 |
| find-url | find-ends-wide | 36.13 | 217.1 | 0.00 | 0 | 0/8 |
| find-url | v45 | 38.41 | 239.8 | 0.00 | 0 | 0/8 |

[all46b](all46b-stats.csv)
