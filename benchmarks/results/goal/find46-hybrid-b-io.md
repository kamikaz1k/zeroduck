### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q21 URL contains | DuckDB | 1236.09 | 9651.4 | 0.00 | 0 | 0/8 |
| Q21 URL contains | find-window | 371.84 | 2891.3 | 0.00 | 0 | 0/8 |
| Q21 URL contains | find-adapt | 374.21 | 2926.2 | 0.00 | 0 | 0/8 |
| Q21 URL contains | v45 | 401.37 | 3134.1 | 0.00 | 0 | 0/8 |
| search-alternating-aaa | DuckDB | 78.38 | 499.5 | 0.00 | 0 | 0/8 |
| search-alternating-aaa | find-window | 4.67 | 27.2 | 0.00 | 0 | 0/8 |
| search-alternating-aaa | find-adapt | 5.52 | 32.1 | 0.00 | 0 | 0/8 |
| search-alternating-aaa | v45 | 5.08 | 30.9 | 0.00 | 0 | 0/8 |
| search-alternating-aaaaa | DuckDB | 72.09 | 439.2 | 0.00 | 0 | 0/8 |
| search-alternating-aaaaa | find-window | 4.41 | 24.3 | 0.00 | 0 | 0/8 |
| search-alternating-aaaaa | find-adapt | 4.43 | 25.4 | 0.00 | 0 | 0/8 |
| search-alternating-aaaaa | v45 | 4.71 | 25.7 | 0.00 | 0 | 0/8 |
| search-alternating-aaab | DuckDB | 65.15 | 413.3 | 0.00 | 0 | 0/8 |
| search-alternating-aaab | find-window | 4.31 | 23.8 | 0.00 | 0 | 0/8 |
| search-alternating-aaab | find-adapt | 4.19 | 23.1 | 0.00 | 0 | 0/8 |
| search-alternating-aaab | v45 | 4.47 | 25.3 | 0.00 | 0 | 0/8 |
| search-alternating-abaaab | DuckDB | 63.17 | 391.2 | 0.00 | 0 | 0/8 |
| search-alternating-abaaab | find-window | 4.17 | 22.4 | 0.00 | 0 | 0/8 |
| search-alternating-abaaab | find-adapt | 4.12 | 21.9 | 0.00 | 0 | 0/8 |
| search-alternating-abaaab | v45 | 52.81 | 316.0 | 0.00 | 0 | 0/8 |
| search-alternating-bbb | DuckDB | 63.97 | 409.8 | 0.00 | 0 | 0/8 |
| search-alternating-bbb | find-window | 4.35 | 24.3 | 0.00 | 0 | 0/8 |
| search-alternating-bbb | find-adapt | 4.09 | 22.1 | 0.00 | 0 | 0/8 |
| search-alternating-bbb | v45 | 4.47 | 24.6 | 0.00 | 0 | 0/8 |
| search-short-aca | DuckDB | 4.88 | 24.5 | 0.00 | 0 | 0/8 |
| search-short-aca | find-window | 1.95 | 10.0 | 0.00 | 0 | 0/8 |
| search-short-aca | find-adapt | 2.02 | 10.3 | 0.00 | 0 | 0/8 |
| search-short-aca | v45 | 1.78 | 8.9 | 0.00 | 0 | 0/8 |
| search-short-abaaaaac | DuckDB | 12.88 | 72.8 | 0.00 | 0 | 0/8 |
| search-short-abaaaaac | find-window | 2.38 | 12.6 | 0.00 | 0 | 0/8 |
| search-short-abaaaaac | find-adapt | 2.32 | 12.2 | 0.00 | 0 | 0/8 |
| search-short-abaaaaac | v45 | 6.17 | 35.5 | 0.00 | 0 | 0/8 |
| search-labels-penXing | DuckDB | 21.92 | 126.6 | 0.00 | 0 | 0/8 |
| search-labels-penXing | find-window | 4.27 | 24.9 | 0.00 | 0 | 0/8 |
| search-labels-penXing | find-adapt | 4.00 | 23.1 | 0.00 | 0 | 0/8 |
| search-labels-penXing | v45 | 14.05 | 83.4 | 0.00 | 0 | 0/8 |
| search-labels-просмотр | DuckDB | 10.43 | 58.1 | 0.00 | 0 | 0/8 |
| search-labels-просмотр | find-window | 3.54 | 23.3 | 0.00 | 0 | 0/8 |
| search-labels-просмотр | find-adapt | 3.55 | 22.7 | 0.00 | 0 | 0/8 |
| search-labels-просмотр | v45 | 3.65 | 24.1 | 0.00 | 0 | 0/8 |
| search-labels-réussi | DuckDB | 16.93 | 93.3 | 0.00 | 0 | 0/8 |
| search-labels-réussi | find-window | 5.90 | 35.0 | 0.00 | 0 | 0/8 |
| search-labels-réussi | find-adapt | 5.27 | 30.7 | 0.00 | 0 | 0/8 |
| search-labels-réussi | v45 | 5.40 | 32.1 | 0.00 | 0 | 0/8 |
| search-short-cba | DuckDB | 12.71 | 65.0 | 0.00 | 0 | 0/8 |
| search-short-cba | find-window | 2.51 | 13.0 | 0.00 | 0 | 0/8 |
| search-short-cba | find-adapt | 2.39 | 13.2 | 0.00 | 0 | 0/8 |
| search-short-cba | v45 | 2.44 | 12.2 | 0.00 | 0 | 0/8 |
| search-short-abac | DuckDB | 4.46 | 22.9 | 0.00 | 0 | 0/8 |
| search-short-abac | find-window | 2.00 | 9.9 | 0.00 | 0 | 0/8 |
| search-short-abac | find-adapt | 1.97 | 10.0 | 0.00 | 0 | 0/8 |
| search-short-abac | v45 | 1.78 | 8.7 | 0.00 | 0 | 0/8 |
| find-url | DuckDB | 151.88 | 981.5 | 0.00 | 0 | 0/8 |
| find-url | find-window | 45.09 | 312.5 | 0.00 | 0 | 0/8 |
| find-url | find-adapt | 41.76 | 285.1 | 0.00 | 0 | 0/8 |
| find-url | v45 | 47.93 | 317.8 | 0.00 | 0 | 0/8 |
| find-byte | DuckDB | 96.45 | 647.7 | 0.00 | 0 | 0/8 |
| find-byte | find-window | 33.48 | 209.0 | 0.00 | 0 | 0/8 |
| find-byte | find-adapt | 32.02 | 210.1 | 0.00 | 0 | 0/8 |
| find-byte | v45 | 33.46 | 208.8 | 0.00 | 0 | 0/8 |
| find-pair | DuckDB | 193.13 | 1263.4 | 0.00 | 0 | 0/8 |
| find-pair | find-window | 38.69 | 243.6 | 0.00 | 0 | 0/8 |
| find-pair | find-adapt | 38.44 | 248.3 | 0.00 | 0 | 0/8 |
| find-pair | v45 | 40.49 | 264.1 | 0.00 | 0 | 0/8 |
| find-common | DuckDB | 103.89 | 662.3 | 0.00 | 0 | 0/8 |
| find-common | find-window | 35.36 | 234.8 | 0.00 | 0 | 0/8 |
| find-common | find-adapt | 39.33 | 239.1 | 0.00 | 0 | 0/8 |
| find-common | v45 | 32.77 | 211.5 | 0.00 | 0 | 0/8 |
| find-rare | DuckDB | 126.84 | 851.8 | 0.00 | 0 | 0/8 |
| find-rare | find-window | 35.61 | 228.3 | 0.00 | 0 | 0/8 |
| find-rare | find-adapt | 36.73 | 224.4 | 0.00 | 0 | 0/8 |
| find-rare | v45 | 40.93 | 247.5 | 0.00 | 0 | 0/8 |
| find-encoded | DuckDB | 104.75 | 703.0 | 0.00 | 0 | 0/8 |
| find-encoded | find-window | 34.34 | 212.0 | 0.00 | 0 | 0/8 |
| find-encoded | find-adapt | 32.57 | 207.0 | 0.00 | 0 | 0/8 |
| find-encoded | v45 | 36.05 | 226.4 | 0.00 | 0 | 0/8 |
| find-title | DuckDB | 292.28 | 1882.4 | 0.00 | 0 | 0/8 |
| find-title | find-window | 57.24 | 371.6 | 0.00 | 0 | 0/8 |
| find-title | find-adapt | 56.95 | 374.1 | 0.00 | 0 | 0/8 |
| find-title | v45 | 59.27 | 390.1 | 0.00 | 0 | 0/8 |
| find-utf8 | DuckDB | 609.17 | 3958.9 | 0.00 | 0 | 0/8 |
| find-utf8 | find-window | 60.42 | 394.8 | 0.00 | 0 | 0/8 |
| find-utf8 | find-adapt | 56.58 | 390.8 | 0.00 | 0 | 0/8 |
| find-utf8 | v45 | 61.35 | 402.6 | 0.00 | 0 | 0/8 |

[find46-hybrid-b](find46-hybrid-b-stats.csv)
