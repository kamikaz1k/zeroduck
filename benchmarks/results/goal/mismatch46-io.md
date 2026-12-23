### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q21 URL contains | DuckDB | 1302.40 | 10218.6 | 0.00 | 0 | 3/8 |
| Q21 URL contains | find-adapt | 442.00 | 3465.2 | 0.00 | 0 | 1/8 |
| Q21 URL contains | find-all | 414.34 | 3235.3 | 0.00 | 0 | 1/8 |
| Q21 URL contains | v45 | 442.58 | 3465.6 | 0.00 | 0 | 0/8 |
| search-alternating-aaa | DuckDB | 66.94 | 421.1 | 0.00 | 0 | 0/8 |
| search-alternating-aaa | find-adapt | 4.27 | 23.6 | 0.00 | 0 | 0/8 |
| search-alternating-aaa | find-all | 52.93 | 316.1 | 0.00 | 0 | 0/8 |
| search-alternating-aaa | v45 | 4.39 | 24.2 | 0.00 | 0 | 0/8 |
| search-alternating-aaaaa | DuckDB | 63.98 | 380.0 | 0.00 | 0 | 0/8 |
| search-alternating-aaaaa | find-adapt | 4.10 | 22.0 | 0.00 | 0 | 0/8 |
| search-alternating-aaaaa | find-all | 51.88 | 311.0 | 0.00 | 0 | 0/8 |
| search-alternating-aaaaa | v45 | 4.35 | 23.7 | 0.00 | 0 | 0/8 |
| search-alternating-aaab | DuckDB | 64.18 | 403.6 | 0.00 | 0 | 0/8 |
| search-alternating-aaab | find-adapt | 4.14 | 23.1 | 0.00 | 0 | 0/8 |
| search-alternating-aaab | find-all | 51.82 | 311.1 | 0.00 | 0 | 0/8 |
| search-alternating-aaab | v45 | 4.34 | 23.7 | 0.00 | 0 | 0/8 |
| search-alternating-abaaab | DuckDB | 70.32 | 427.7 | 0.00 | 0 | 0/8 |
| search-alternating-abaaab | find-adapt | 4.14 | 22.0 | 0.00 | 0 | 0/8 |
| search-alternating-abaaab | find-all | 54.92 | 331.9 | 0.00 | 0 | 0/8 |
| search-alternating-abaaab | v45 | 53.01 | 315.8 | 0.00 | 0 | 0/8 |
| search-alternating-bbb | DuckDB | 64.24 | 394.3 | 0.00 | 0 | 0/8 |
| search-alternating-bbb | find-adapt | 4.10 | 22.9 | 0.00 | 0 | 0/8 |
| search-alternating-bbb | find-all | 52.74 | 326.0 | 0.00 | 0 | 0/8 |
| search-alternating-bbb | v45 | 4.35 | 23.9 | 0.00 | 0 | 0/8 |
| search-short-aca | DuckDB | 4.88 | 25.4 | 0.00 | 0 | 0/8 |
| search-short-aca | find-adapt | 2.04 | 10.5 | 0.00 | 0 | 0/8 |
| search-short-aca | find-all | 2.27 | 12.0 | 0.00 | 0 | 0/8 |
| search-short-aca | v45 | 1.75 | 9.1 | 0.00 | 0 | 0/8 |
| search-short-abaaaaac | DuckDB | 12.86 | 75.9 | 0.00 | 0 | 0/8 |
| search-short-abaaaaac | find-adapt | 2.40 | 12.6 | 0.00 | 0 | 0/8 |
| search-short-abaaaaac | find-all | 5.88 | 33.4 | 0.00 | 0 | 0/8 |
| search-short-abaaaaac | v45 | 6.27 | 35.8 | 0.00 | 0 | 0/8 |
| search-labels-penXing | DuckDB | 20.18 | 119.6 | 0.00 | 0 | 0/8 |
| search-labels-penXing | find-adapt | 3.30 | 21.2 | 0.00 | 0 | 0/8 |
| search-labels-penXing | find-all | 9.82 | 73.4 | 0.00 | 0 | 0/8 |
| search-labels-penXing | v45 | 10.09 | 75.4 | 0.00 | 0 | 0/8 |
| search-labels-peNdXng | DuckDB | 17.68 | 117.0 | 0.00 | 0 | 0/8 |
| search-labels-peNdXng | find-adapt | 3.35 | 21.4 | 0.00 | 0 | 0/8 |
| search-labels-peNdXng | find-all | 9.70 | 72.6 | 0.00 | 0 | 0/8 |
| search-labels-peNdXng | v45 | 10.05 | 75.2 | 0.00 | 0 | 0/8 |
| search-labels-ndind | DuckDB | 26.16 | 167.7 | 0.00 | 0 | 0/8 |
| search-labels-ndind | find-adapt | 3.77 | 24.7 | 0.00 | 0 | 0/8 |
| search-labels-ndind | find-all | 3.54 | 23.2 | 0.00 | 0 | 0/8 |
| search-labels-ndind | v45 | 9.92 | 73.9 | 0.00 | 0 | 0/8 |
| search-alternating-abababa | DuckDB | 9.23 | 48.7 | 0.00 | 0 | 0/8 |
| search-alternating-abababa | find-adapt | 3.46 | 18.2 | 0.00 | 0 | 0/8 |
| search-alternating-abababa | find-all | 3.40 | 17.8 | 0.00 | 0 | 0/8 |
| search-alternating-abababa | v45 | 3.28 | 17.4 | 0.00 | 0 | 0/8 |
| search-alternating-ababab | DuckDB | 9.58 | 47.1 | 0.00 | 0 | 0/8 |
| search-alternating-ababab | find-adapt | 3.45 | 18.2 | 0.00 | 0 | 0/8 |
| search-alternating-ababab | find-all | 3.36 | 17.6 | 0.00 | 0 | 0/8 |
| search-alternating-ababab | v45 | 3.29 | 17.2 | 0.00 | 0 | 0/8 |
| search-labels-dang | DuckDB | 21.16 | 124.8 | 0.00 | 0 | 0/8 |
| search-labels-dang | find-adapt | 3.34 | 21.4 | 0.00 | 0 | 0/8 |
| search-labels-dang | find-all | 9.65 | 71.8 | 0.00 | 0 | 0/8 |
| search-labels-dang | v45 | 3.45 | 22.5 | 0.00 | 0 | 0/8 |
| search-alternating-abac | DuckDB | 65.58 | 391.1 | 0.00 | 0 | 0/8 |
| search-alternating-abac | find-adapt | 4.14 | 22.2 | 0.00 | 0 | 0/8 |
| search-alternating-abac | find-all | 4.08 | 21.9 | 0.00 | 0 | 0/8 |
| search-alternating-abac | v45 | 52.61 | 315.3 | 0.00 | 0 | 0/8 |
| search-alternating-abababac | DuckDB | 64.45 | 393.6 | 0.00 | 0 | 0/8 |
| search-alternating-abababac | find-adapt | 4.19 | 22.4 | 0.00 | 0 | 0/8 |
| search-alternating-abababac | find-all | 4.06 | 21.9 | 0.00 | 0 | 0/8 |
| search-alternating-abababac | v45 | 53.82 | 322.8 | 0.00 | 0 | 0/8 |
| search-alternating-baa | DuckDB | 65.03 | 394.1 | 0.00 | 0 | 0/8 |
| search-alternating-baa | find-adapt | 4.08 | 21.9 | 0.00 | 0 | 0/8 |
| search-alternating-baa | find-all | 3.99 | 21.6 | 0.00 | 0 | 0/8 |
| search-alternating-baa | v45 | 52.31 | 312.5 | 0.00 | 0 | 0/8 |
| search-alternating-aac | DuckDB | 73.66 | 438.4 | 0.00 | 0 | 0/8 |
| search-alternating-aac | find-adapt | 4.14 | 22.9 | 0.00 | 0 | 0/8 |
| search-alternating-aac | find-all | 3.98 | 20.8 | 0.00 | 0 | 0/8 |
| search-alternating-aac | v45 | 4.58 | 25.8 | 0.00 | 0 | 0/8 |
| search-labels-pending | DuckDB | 13.10 | 70.1 | 0.00 | 0 | 0/8 |
| search-labels-pending | find-adapt | 4.20 | 23.1 | 0.00 | 0 | 0/8 |
| search-labels-pending | find-all | 4.35 | 23.6 | 0.00 | 0 | 0/8 |
| search-labels-pending | v45 | 4.78 | 26.5 | 0.00 | 0 | 0/8 |
| search-labels-state | DuckDB | 12.35 | 68.4 | 0.00 | 0 | 0/8 |
| search-labels-state | find-adapt | 3.60 | 23.3 | 0.00 | 0 | 0/8 |
| search-labels-state | find-all | 3.58 | 22.7 | 0.00 | 0 | 0/8 |
| search-labels-state | v45 | 3.94 | 26.3 | 0.00 | 0 | 0/8 |
| search-labels-done | DuckDB | 20.78 | 125.3 | 0.00 | 0 | 0/8 |
| search-labels-done | find-adapt | 3.45 | 22.6 | 0.00 | 0 | 0/8 |
| search-labels-done | find-all | 3.54 | 22.7 | 0.00 | 0 | 0/8 |
| search-labels-done | v45 | 3.60 | 23.5 | 0.00 | 0 | 0/8 |
| search-labels-あい | DuckDB | 10.07 | 56.4 | 0.00 | 0 | 0/8 |
| search-labels-あい | find-adapt | 3.46 | 22.4 | 0.00 | 0 | 0/8 |
| search-labels-あい | find-all | 3.44 | 22.1 | 0.00 | 0 | 0/8 |
| search-labels-あい | v45 | 3.63 | 23.5 | 0.00 | 0 | 0/8 |
| search-labels-просмотр | DuckDB | 10.52 | 59.7 | 0.00 | 0 | 0/8 |
| search-labels-просмотр | find-adapt | 4.29 | 24.8 | 0.00 | 0 | 0/8 |
| search-labels-просмотр | find-all | 4.17 | 24.0 | 0.00 | 0 | 0/8 |
| search-labels-просмотр | v45 | 4.40 | 26.1 | 0.00 | 0 | 0/8 |
| search-labels-réussi | DuckDB | 11.57 | 64.8 | 0.00 | 0 | 0/8 |
| search-labels-réussi | find-adapt | 3.68 | 23.3 | 0.00 | 0 | 0/8 |
| search-labels-réussi | find-all | 3.76 | 23.2 | 0.00 | 0 | 0/8 |
| search-labels-réussi | v45 | 3.67 | 23.7 | 0.00 | 0 | 0/8 |
| search-short-cba | DuckDB | 9.72 | 53.5 | 0.00 | 0 | 0/8 |
| search-short-cba | find-adapt | 2.16 | 10.9 | 0.00 | 0 | 0/8 |
| search-short-cba | find-all | 2.09 | 10.6 | 0.00 | 0 | 0/8 |
| search-short-cba | v45 | 2.06 | 10.7 | 0.00 | 0 | 0/8 |
| search-short-abac | DuckDB | 4.72 | 22.7 | 0.00 | 0 | 0/8 |
| search-short-abac | find-adapt | 2.01 | 9.9 | 0.00 | 0 | 0/8 |
| search-short-abac | find-all | 1.98 | 9.9 | 0.00 | 0 | 0/8 |
| search-short-abac | v45 | 1.72 | 8.5 | 0.00 | 0 | 0/8 |
| find-url | DuckDB | 116.67 | 753.9 | 0.00 | 0 | 0/8 |
| find-url | find-adapt | 32.94 | 207.2 | 0.00 | 0 | 0/8 |
| find-url | find-all | 33.49 | 211.2 | 0.00 | 0 | 0/8 |
| find-url | v45 | 38.91 | 242.9 | 0.00 | 0 | 0/8 |
| find-byte | DuckDB | 87.11 | 579.1 | 0.00 | 0 | 0/8 |
| find-byte | find-adapt | 28.75 | 175.6 | 0.00 | 0 | 0/8 |
| find-byte | find-all | 28.77 | 175.2 | 0.00 | 0 | 0/8 |
| find-byte | v45 | 28.38 | 172.8 | 0.00 | 0 | 0/8 |
| find-pair | DuckDB | 155.36 | 1026.2 | 0.00 | 0 | 0/8 |
| find-pair | find-adapt | 33.10 | 214.2 | 0.00 | 0 | 0/8 |
| find-pair | find-all | 34.11 | 219.4 | 0.00 | 0 | 0/8 |
| find-pair | v45 | 35.99 | 227.1 | 0.00 | 0 | 0/8 |
| find-common | DuckDB | 84.21 | 547.6 | 0.00 | 0 | 0/8 |
| find-common | find-adapt | 30.05 | 185.2 | 0.00 | 0 | 0/8 |
| find-common | find-all | 30.12 | 184.7 | 0.00 | 0 | 0/8 |
| find-common | v45 | 29.67 | 180.2 | 0.00 | 0 | 0/8 |
| find-rare | DuckDB | 123.67 | 819.1 | 0.00 | 0 | 0/8 |
| find-rare | find-adapt | 33.38 | 209.1 | 0.00 | 0 | 0/8 |
| find-rare | find-all | 35.41 | 226.5 | 0.00 | 0 | 0/8 |
| find-rare | v45 | 37.13 | 240.9 | 0.00 | 0 | 0/8 |
| find-encoded | DuckDB | 102.34 | 677.6 | 0.00 | 0 | 0/8 |
| find-encoded | find-adapt | 32.03 | 200.6 | 0.00 | 0 | 0/8 |
| find-encoded | find-all | 32.01 | 200.5 | 0.00 | 0 | 0/8 |
| find-encoded | v45 | 35.46 | 222.0 | 0.00 | 0 | 0/8 |
| find-title | DuckDB | 289.60 | 1897.1 | 0.00 | 0 | 0/8 |
| find-title | find-adapt | 53.81 | 382.0 | 0.00 | 0 | 0/8 |
| find-title | find-all | 54.30 | 356.6 | 0.00 | 0 | 0/8 |
| find-title | v45 | 54.75 | 368.5 | 0.00 | 0 | 0/8 |
| find-utf8 | DuckDB | 598.12 | 3921.8 | 0.00 | 0 | 0/8 |
| find-utf8 | find-adapt | 55.30 | 371.4 | 0.00 | 0 | 0/8 |
| find-utf8 | find-all | 73.20 | 491.6 | 0.00 | 0 | 0/8 |
| find-utf8 | v45 | 60.07 | 403.6 | 0.00 | 0 | 0/8 |

[mismatch46](mismatch46-stats.csv)
