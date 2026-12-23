### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q21 URL contains | DuckDB | 1225.18 | 9564.8 | 0.00 | 0 | 0/10 |
| Q21 URL contains | find-32 | 386.66 | 3018.0 | 0.00 | 0 | 2/10 |
| Q21 URL contains | find-word | 449.82 | 3388.5 | 0.00 | 0 | 1/10 |
| Q21 URL contains | find-ends-wide | 412.78 | 3232.9 | 0.00 | 0 | 1/10 |
| Q21 URL contains | v45 | 397.61 | 3105.5 | 0.00 | 0 | 0/10 |
| search-alternating-abac | DuckDB | 70.51 | 437.4 | 0.00 | 0 | 0/10 |
| search-alternating-abac | find-32 | 54.45 | 333.2 | 0.00 | 0 | 0/10 |
| search-alternating-abac | find-word | 70.76 | 426.7 | 0.00 | 0 | 0/10 |
| search-alternating-abac | find-ends-wide | 30.41 | 175.7 | 0.00 | 0 | 0/10 |
| search-alternating-abac | v45 | 58.19 | 365.4 | 0.00 | 0 | 0/10 |
| search-alternating-abababac | DuckDB | 65.08 | 406.1 | 0.00 | 0 | 0/10 |
| search-alternating-abababac | find-32 | 55.04 | 330.1 | 0.00 | 0 | 0/10 |
| search-alternating-abababac | find-word | 72.68 | 435.3 | 0.00 | 0 | 0/10 |
| search-alternating-abababac | find-ends-wide | 29.09 | 170.6 | 0.00 | 0 | 0/10 |
| search-alternating-abababac | v45 | 53.44 | 320.5 | 0.00 | 0 | 0/10 |
| search-alternating-baa | DuckDB | 67.49 | 425.6 | 0.00 | 0 | 0/10 |
| search-alternating-baa | find-32 | 53.28 | 324.1 | 0.00 | 0 | 0/10 |
| search-alternating-baa | find-word | 70.21 | 421.3 | 0.00 | 0 | 0/10 |
| search-alternating-baa | find-ends-wide | 28.46 | 166.6 | 0.00 | 0 | 0/10 |
| search-alternating-baa | v45 | 53.23 | 320.3 | 0.00 | 0 | 0/10 |
| search-alternating-aac | DuckDB | 67.90 | 428.1 | 0.00 | 0 | 0/10 |
| search-alternating-aac | find-32 | 4.93 | 25.8 | 0.00 | 0 | 0/10 |
| search-alternating-aac | find-word | 4.22 | 23.9 | 0.00 | 0 | 0/10 |
| search-alternating-aac | find-ends-wide | 4.18 | 24.0 | 0.00 | 0 | 0/10 |
| search-alternating-aac | v45 | 4.53 | 26.0 | 0.00 | 0 | 0/10 |
| search-labels-pending | DuckDB | 11.33 | 64.4 | 0.00 | 0 | 0/10 |
| search-labels-pending | find-32 | 4.44 | 24.4 | 0.00 | 0 | 0/10 |
| search-labels-pending | find-word | 3.61 | 21.5 | 0.00 | 0 | 0/10 |
| search-labels-pending | find-ends-wide | 3.54 | 21.3 | 0.00 | 0 | 0/10 |
| search-labels-pending | v45 | 3.52 | 22.4 | 0.00 | 0 | 0/10 |
| search-labels-state | DuckDB | 12.76 | 69.7 | 0.00 | 0 | 0/10 |
| search-labels-state | find-32 | 4.00 | 26.4 | 0.00 | 0 | 0/10 |
| search-labels-state | find-word | 3.91 | 25.7 | 0.00 | 0 | 0/10 |
| search-labels-state | find-ends-wide | 4.00 | 24.1 | 0.00 | 0 | 0/10 |
| search-labels-state | v45 | 4.30 | 26.6 | 0.00 | 0 | 0/10 |
| search-labels-done | DuckDB | 22.38 | 129.1 | 0.00 | 0 | 0/10 |
| search-labels-done | find-32 | 4.57 | 26.2 | 0.00 | 0 | 0/10 |
| search-labels-done | find-word | 4.44 | 24.9 | 0.00 | 0 | 0/10 |
| search-labels-done | find-ends-wide | 4.25 | 25.5 | 0.00 | 0 | 0/10 |
| search-labels-done | v45 | 3.97 | 24.1 | 0.00 | 0 | 0/10 |
| search-labels-あい | DuckDB | 10.93 | 58.3 | 0.00 | 0 | 0/10 |
| search-labels-あい | find-32 | 3.52 | 22.8 | 0.00 | 0 | 0/10 |
| search-labels-あい | find-word | 3.45 | 22.2 | 0.00 | 0 | 0/10 |
| search-labels-あい | find-ends-wide | 3.59 | 22.7 | 0.00 | 0 | 0/10 |
| search-labels-あい | v45 | 3.55 | 23.5 | 0.00 | 0 | 0/10 |
| search-labels-просмотр | DuckDB | 10.16 | 57.3 | 0.00 | 0 | 0/10 |
| search-labels-просмотр | find-32 | 3.48 | 23.1 | 0.00 | 0 | 0/10 |
| search-labels-просмотр | find-word | 3.50 | 22.7 | 0.00 | 0 | 0/10 |
| search-labels-просмотр | find-ends-wide | 3.59 | 22.9 | 0.00 | 0 | 0/10 |
| search-labels-просмотр | v45 | 3.64 | 23.9 | 0.00 | 0 | 0/10 |
| search-labels-réussi | DuckDB | 11.40 | 63.0 | 0.00 | 0 | 0/10 |
| search-labels-réussi | find-32 | 3.44 | 22.6 | 0.00 | 0 | 0/10 |
| search-labels-réussi | find-word | 3.43 | 22.2 | 0.00 | 0 | 0/10 |
| search-labels-réussi | find-ends-wide | 3.54 | 22.5 | 0.00 | 0 | 0/10 |
| search-labels-réussi | v45 | 3.54 | 23.5 | 0.00 | 0 | 0/10 |
| search-short-cba | DuckDB | 9.68 | 53.6 | 0.00 | 0 | 0/10 |
| search-short-cba | find-32 | 1.96 | 9.9 | 0.00 | 0 | 0/10 |
| search-short-cba | find-word | 1.94 | 9.7 | 0.00 | 0 | 0/10 |
| search-short-cba | find-ends-wide | 2.01 | 10.3 | 0.00 | 0 | 0/10 |
| search-short-cba | v45 | 2.03 | 10.2 | 0.00 | 0 | 0/10 |
| search-short-abac | DuckDB | 6.45 | 30.7 | 0.00 | 0 | 0/10 |
| search-short-abac | find-32 | 2.10 | 10.8 | 0.00 | 0 | 0/10 |
| search-short-abac | find-word | 2.04 | 10.7 | 0.00 | 0 | 0/10 |
| search-short-abac | find-ends-wide | 1.95 | 10.2 | 0.00 | 0 | 0/10 |
| search-short-abac | v45 | 1.89 | 10.3 | 0.00 | 0 | 0/10 |
| find-url | DuckDB | 113.42 | 749.2 | 0.00 | 0 | 0/10 |
| find-url | find-32 | 36.95 | 233.4 | 0.00 | 0 | 0/10 |
| find-url | find-word | 37.01 | 228.5 | 0.00 | 0 | 0/10 |
| find-url | find-ends-wide | 35.17 | 220.4 | 0.00 | 0 | 0/10 |
| find-url | v45 | 39.50 | 247.2 | 0.00 | 0 | 0/10 |
| find-byte | DuckDB | 91.88 | 591.7 | 0.00 | 0 | 0/10 |
| find-byte | find-32 | 30.54 | 184.0 | 0.00 | 0 | 0/10 |
| find-byte | find-word | 29.46 | 187.0 | 0.00 | 0 | 0/10 |
| find-byte | find-ends-wide | 29.23 | 177.8 | 0.00 | 0 | 0/10 |
| find-byte | v45 | 28.91 | 176.4 | 0.00 | 0 | 0/10 |
| find-pair | DuckDB | 166.83 | 1117.4 | 0.00 | 0 | 0/10 |
| find-pair | find-32 | 38.68 | 238.4 | 0.00 | 0 | 0/10 |
| find-pair | find-word | 33.68 | 215.9 | 0.00 | 0 | 0/10 |
| find-pair | find-ends-wide | 34.59 | 220.3 | 0.00 | 0 | 0/10 |
| find-pair | v45 | 38.46 | 242.4 | 0.00 | 0 | 0/10 |
| find-common | DuckDB | 92.88 | 579.7 | 0.00 | 0 | 0/10 |
| find-common | find-32 | 32.73 | 207.3 | 0.00 | 0 | 0/10 |
| find-common | find-word | 30.81 | 200.4 | 0.00 | 0 | 0/10 |
| find-common | find-ends-wide | 30.72 | 186.0 | 0.00 | 0 | 0/10 |
| find-common | v45 | 29.42 | 183.2 | 0.00 | 0 | 0/10 |
| find-rare | DuckDB | 131.24 | 856.6 | 0.00 | 0 | 0/10 |
| find-rare | find-32 | 35.85 | 229.5 | 0.00 | 0 | 0/10 |
| find-rare | find-word | 34.76 | 217.7 | 0.00 | 0 | 0/10 |
| find-rare | find-ends-wide | 37.45 | 233.7 | 0.00 | 0 | 0/10 |
| find-rare | v45 | 37.41 | 236.4 | 0.00 | 0 | 0/10 |
| find-encoded | DuckDB | 119.20 | 778.3 | 0.00 | 0 | 0/10 |
| find-encoded | find-32 | 33.31 | 217.1 | 0.00 | 0 | 0/10 |
| find-encoded | find-word | 33.16 | 221.5 | 0.00 | 0 | 0/10 |
| find-encoded | find-ends-wide | 36.73 | 221.4 | 0.00 | 0 | 0/10 |
| find-encoded | v45 | 38.97 | 254.3 | 0.00 | 0 | 0/10 |
| find-title | DuckDB | 281.07 | 1846.9 | 0.00 | 0 | 0/10 |
| find-title | find-32 | 54.15 | 362.1 | 0.00 | 0 | 0/10 |
| find-title | find-word | 52.55 | 351.9 | 0.00 | 0 | 0/10 |
| find-title | find-ends-wide | 52.38 | 347.9 | 0.00 | 0 | 0/10 |
| find-title | v45 | 57.05 | 380.0 | 0.00 | 0 | 0/10 |
| find-utf8 | DuckDB | 563.45 | 3735.5 | 0.00 | 0 | 0/10 |
| find-utf8 | find-32 | 57.13 | 379.9 | 0.00 | 0 | 0/10 |
| find-utf8 | find-word | 56.98 | 380.1 | 0.00 | 0 | 0/10 |
| find-utf8 | find-ends-wide | 62.30 | 424.0 | 0.00 | 0 | 0/10 |
| find-utf8 | v45 | 56.95 | 384.0 | 0.00 | 0 | 0/10 |

[substrings46](substrings46-stats.csv)
