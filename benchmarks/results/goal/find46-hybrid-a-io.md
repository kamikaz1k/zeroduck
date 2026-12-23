### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q21 URL contains | DuckDB | 1873.42 | 14461.5 | 0.00 | 0 | 2/8 |
| Q21 URL contains | find-adapt | 419.67 | 3291.7 | 0.00 | 0 | 1/8 |
| Q21 URL contains | find-window | 503.30 | 3946.5 | 0.00 | 0 | 2/8 |
| Q21 URL contains | v45 | 570.27 | 4423.2 | 0.00 | 0 | 1/8 |
| find-utf8 | DuckDB | 664.11 | 4372.2 | 0.00 | 0 | 0/8 |
| find-utf8 | find-adapt | 66.67 | 448.3 | 0.00 | 0 | 0/8 |
| find-utf8 | find-window | 61.54 | 409.6 | 0.00 | 0 | 0/8 |
| find-utf8 | v45 | 69.22 | 473.9 | 0.00 | 0 | 0/8 |
| find-title | DuckDB | 266.86 | 1775.6 | 0.00 | 0 | 0/8 |
| find-title | find-adapt | 57.79 | 387.8 | 0.00 | 0 | 0/8 |
| find-title | find-window | 55.93 | 370.4 | 0.00 | 0 | 0/8 |
| find-title | v45 | 65.54 | 417.5 | 0.00 | 0 | 0/8 |
| find-encoded | DuckDB | 107.90 | 702.9 | 0.00 | 0 | 0/8 |
| find-encoded | find-adapt | 33.63 | 204.1 | 0.00 | 0 | 0/8 |
| find-encoded | find-window | 33.93 | 218.5 | 0.00 | 0 | 0/8 |
| find-encoded | v45 | 36.44 | 227.6 | 0.00 | 0 | 0/8 |
| find-rare | DuckDB | 123.46 | 822.0 | 0.00 | 0 | 0/8 |
| find-rare | find-adapt | 33.95 | 211.4 | 0.00 | 0 | 0/8 |
| find-rare | find-window | 35.37 | 218.0 | 0.00 | 0 | 0/8 |
| find-rare | v45 | 37.44 | 236.4 | 0.00 | 0 | 0/8 |
| find-common | DuckDB | 88.50 | 568.0 | 0.00 | 0 | 0/8 |
| find-common | find-adapt | 30.95 | 196.3 | 0.00 | 0 | 0/8 |
| find-common | find-window | 31.41 | 207.5 | 0.00 | 0 | 0/8 |
| find-common | v45 | 31.24 | 188.6 | 0.00 | 0 | 0/8 |
| find-pair | DuckDB | 187.55 | 1295.3 | 0.00 | 0 | 0/8 |
| find-pair | find-adapt | 43.04 | 298.3 | 0.00 | 0 | 0/8 |
| find-pair | find-window | 43.69 | 286.5 | 0.00 | 0 | 0/8 |
| find-pair | v45 | 55.41 | 355.1 | 0.00 | 0 | 0/8 |
| find-byte | DuckDB | 100.10 | 637.0 | 0.00 | 0 | 0/8 |
| find-byte | find-adapt | 32.77 | 197.8 | 0.00 | 0 | 0/8 |
| find-byte | find-window | 30.67 | 191.9 | 0.00 | 0 | 0/8 |
| find-byte | v45 | 31.92 | 198.2 | 0.00 | 0 | 0/8 |
| find-url | DuckDB | 118.83 | 799.1 | 0.00 | 0 | 0/8 |
| find-url | find-adapt | 35.48 | 218.5 | 0.00 | 0 | 0/8 |
| find-url | find-window | 35.38 | 219.3 | 0.00 | 0 | 0/8 |
| find-url | v45 | 39.67 | 247.3 | 0.00 | 0 | 0/8 |
| search-short-abac | DuckDB | 5.68 | 27.3 | 0.00 | 0 | 0/8 |
| search-short-abac | find-adapt | 2.66 | 12.5 | 0.00 | 0 | 0/8 |
| search-short-abac | find-window | 2.33 | 11.8 | 0.00 | 0 | 0/8 |
| search-short-abac | v45 | 2.29 | 11.0 | 0.00 | 0 | 0/8 |
| search-short-cba | DuckDB | 10.69 | 59.0 | 0.00 | 0 | 0/8 |
| search-short-cba | find-adapt | 2.25 | 12.3 | 0.00 | 0 | 0/8 |
| search-short-cba | find-window | 2.39 | 12.2 | 0.00 | 0 | 0/8 |
| search-short-cba | v45 | 2.24 | 11.6 | 0.00 | 0 | 0/8 |
| search-labels-réussi | DuckDB | 14.35 | 73.0 | 0.00 | 0 | 0/8 |
| search-labels-réussi | find-adapt | 5.05 | 28.8 | 0.00 | 0 | 0/8 |
| search-labels-réussi | find-window | 4.67 | 26.7 | 0.00 | 0 | 0/8 |
| search-labels-réussi | v45 | 4.78 | 27.9 | 0.00 | 0 | 0/8 |
| search-labels-просмотр | DuckDB | 10.35 | 59.2 | 0.00 | 0 | 0/8 |
| search-labels-просмотр | find-adapt | 4.22 | 24.9 | 0.00 | 0 | 0/8 |
| search-labels-просмотр | find-window | 4.26 | 24.9 | 0.00 | 0 | 0/8 |
| search-labels-просмотр | v45 | 4.55 | 26.1 | 0.00 | 0 | 0/8 |
| search-labels-penXing | DuckDB | 21.74 | 129.5 | 0.00 | 0 | 0/8 |
| search-labels-penXing | find-adapt | 4.07 | 23.9 | 0.00 | 0 | 0/8 |
| search-labels-penXing | find-window | 4.29 | 23.5 | 0.00 | 0 | 0/8 |
| search-labels-penXing | v45 | 14.44 | 81.9 | 0.00 | 0 | 0/8 |
| search-short-abaaaaac | DuckDB | 13.43 | 74.5 | 0.00 | 0 | 0/8 |
| search-short-abaaaaac | find-adapt | 2.44 | 13.1 | 0.00 | 0 | 0/8 |
| search-short-abaaaaac | find-window | 2.53 | 13.0 | 0.00 | 0 | 0/8 |
| search-short-abaaaaac | v45 | 6.30 | 37.3 | 0.00 | 0 | 0/8 |
| search-short-aca | DuckDB | 6.48 | 28.4 | 0.00 | 0 | 0/8 |
| search-short-aca | find-adapt | 2.43 | 12.0 | 0.00 | 0 | 0/8 |
| search-short-aca | find-window | 2.15 | 11.5 | 0.00 | 0 | 0/8 |
| search-short-aca | v45 | 2.38 | 12.0 | 0.00 | 0 | 0/8 |
| search-alternating-bbb | DuckDB | 65.57 | 427.1 | 0.00 | 0 | 0/8 |
| search-alternating-bbb | find-adapt | 4.32 | 22.7 | 0.00 | 0 | 0/8 |
| search-alternating-bbb | find-window | 4.06 | 21.7 | 0.00 | 0 | 0/8 |
| search-alternating-bbb | v45 | 4.35 | 23.8 | 0.00 | 0 | 0/8 |
| search-alternating-abaaab | DuckDB | 64.66 | 406.4 | 0.00 | 0 | 0/8 |
| search-alternating-abaaab | find-adapt | 4.18 | 22.7 | 0.00 | 0 | 0/8 |
| search-alternating-abaaab | find-window | 4.16 | 22.8 | 0.00 | 0 | 0/8 |
| search-alternating-abaaab | v45 | 53.53 | 323.5 | 0.00 | 0 | 0/8 |
| search-alternating-aaab | DuckDB | 74.90 | 486.4 | 0.00 | 0 | 0/8 |
| search-alternating-aaab | find-adapt | 5.10 | 30.4 | 0.00 | 0 | 0/8 |
| search-alternating-aaab | find-window | 5.17 | 31.8 | 0.00 | 0 | 0/8 |
| search-alternating-aaab | v45 | 5.83 | 30.9 | 0.00 | 0 | 0/8 |
| search-alternating-aaaaa | DuckDB | 75.55 | 484.1 | 0.00 | 0 | 0/8 |
| search-alternating-aaaaa | find-adapt | 5.18 | 29.4 | 0.00 | 0 | 0/8 |
| search-alternating-aaaaa | find-window | 4.87 | 27.1 | 0.00 | 0 | 0/8 |
| search-alternating-aaaaa | v45 | 5.47 | 31.9 | 0.00 | 0 | 0/8 |
| search-alternating-aaa | DuckDB | 65.05 | 408.3 | 0.00 | 0 | 0/8 |
| search-alternating-aaa | find-adapt | 4.26 | 23.0 | 0.00 | 0 | 0/8 |
| search-alternating-aaa | find-window | 4.26 | 22.5 | 0.00 | 0 | 0/8 |
| search-alternating-aaa | v45 | 4.48 | 24.3 | 0.00 | 0 | 0/8 |

[find46-hybrid-a](find46-hybrid-a-stats.csv)
