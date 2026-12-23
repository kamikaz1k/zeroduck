### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q21 URL contains | DuckDB | 1363.01 | 10466.2 | 0.00 | 0 | 0/8 |
| Q21 URL contains | find-adapt16 | 460.55 | 3607.8 | 0.00 | 0 | 0/8 |
| Q21 URL contains | find-adapt | 430.53 | 3370.8 | 0.00 | 0 | 1/8 |
| Q21 URL contains | v45 | 413.47 | 3218.1 | 0.00 | 0 | 1/8 |
| find-utf8 | DuckDB | 568.61 | 3801.2 | 0.00 | 0 | 0/8 |
| find-utf8 | find-adapt16 | 61.41 | 409.0 | 0.00 | 0 | 0/8 |
| find-utf8 | find-adapt | 58.35 | 394.6 | 0.00 | 0 | 0/8 |
| find-utf8 | v45 | 56.90 | 385.5 | 0.00 | 0 | 0/8 |
| find-title | DuckDB | 292.67 | 1926.0 | 0.00 | 0 | 0/8 |
| find-title | find-adapt16 | 58.93 | 405.4 | 0.00 | 0 | 0/8 |
| find-title | find-adapt | 60.32 | 373.1 | 0.00 | 0 | 0/8 |
| find-title | v45 | 75.12 | 518.1 | 0.00 | 0 | 0/8 |
| find-encoded | DuckDB | 111.17 | 724.9 | 0.00 | 0 | 0/8 |
| find-encoded | find-adapt16 | 38.94 | 245.6 | 0.00 | 0 | 0/8 |
| find-encoded | find-adapt | 33.49 | 213.9 | 0.00 | 0 | 0/8 |
| find-encoded | v45 | 38.70 | 240.8 | 0.00 | 0 | 0/8 |
| find-rare | DuckDB | 140.82 | 918.6 | 0.00 | 0 | 0/8 |
| find-rare | find-adapt16 | 42.28 | 277.0 | 0.00 | 0 | 0/8 |
| find-rare | find-adapt | 38.82 | 265.7 | 0.00 | 0 | 0/8 |
| find-rare | v45 | 43.34 | 290.0 | 0.00 | 0 | 0/8 |
| find-common | DuckDB | 95.20 | 618.5 | 0.00 | 0 | 0/8 |
| find-common | find-adapt16 | 30.99 | 199.5 | 0.00 | 0 | 0/8 |
| find-common | find-adapt | 32.00 | 206.9 | 0.00 | 0 | 0/8 |
| find-common | v45 | 30.91 | 195.6 | 0.00 | 0 | 0/8 |
| find-pair | DuckDB | 158.35 | 1035.9 | 0.00 | 0 | 0/8 |
| find-pair | find-adapt16 | 40.31 | 242.2 | 0.00 | 0 | 0/8 |
| find-pair | find-adapt | 33.22 | 207.2 | 0.00 | 0 | 0/8 |
| find-pair | v45 | 36.11 | 226.7 | 0.00 | 0 | 0/8 |
| find-byte | DuckDB | 90.19 | 596.5 | 0.00 | 0 | 0/8 |
| find-byte | find-adapt16 | 29.73 | 188.7 | 0.00 | 0 | 0/8 |
| find-byte | find-adapt | 29.42 | 182.4 | 0.00 | 0 | 0/8 |
| find-byte | v45 | 30.60 | 183.5 | 0.00 | 0 | 0/8 |
| find-url | DuckDB | 116.95 | 784.7 | 0.00 | 0 | 0/8 |
| find-url | find-adapt16 | 39.66 | 249.3 | 0.00 | 0 | 0/8 |
| find-url | find-adapt | 33.94 | 222.8 | 0.00 | 0 | 0/8 |
| find-url | v45 | 41.73 | 261.0 | 0.00 | 0 | 0/8 |
| search-short-abac | DuckDB | 4.51 | 21.1 | 0.00 | 0 | 0/8 |
| search-short-abac | find-adapt16 | 1.76 | 8.6 | 0.00 | 0 | 0/8 |
| search-short-abac | find-adapt | 1.94 | 9.8 | 0.00 | 0 | 0/8 |
| search-short-abac | v45 | 1.70 | 8.5 | 0.00 | 0 | 0/8 |
| search-short-cba | DuckDB | 10.88 | 60.0 | 0.00 | 0 | 0/8 |
| search-short-cba | find-adapt16 | 2.31 | 12.3 | 0.00 | 0 | 0/8 |
| search-short-cba | find-adapt | 2.24 | 11.4 | 0.00 | 0 | 0/8 |
| search-short-cba | v45 | 2.08 | 11.1 | 0.00 | 0 | 0/8 |
| search-labels-réussi | DuckDB | 11.49 | 65.2 | 0.00 | 0 | 0/8 |
| search-labels-réussi | find-adapt16 | 4.51 | 26.2 | 0.00 | 0 | 0/8 |
| search-labels-réussi | find-adapt | 4.09 | 23.6 | 0.00 | 0 | 0/8 |
| search-labels-réussi | v45 | 4.35 | 25.4 | 0.00 | 0 | 0/8 |
| search-labels-просмотр | DuckDB | 10.59 | 55.9 | 0.00 | 0 | 0/8 |
| search-labels-просмотр | find-adapt16 | 3.76 | 24.6 | 0.00 | 0 | 0/8 |
| search-labels-просмотр | find-adapt | 3.48 | 22.5 | 0.00 | 0 | 0/8 |
| search-labels-просмотр | v45 | 3.60 | 23.5 | 0.00 | 0 | 0/8 |
| search-labels-あい | DuckDB | 22.81 | 99.4 | 0.00 | 0 | 0/8 |
| search-labels-あい | find-adapt16 | 6.47 | 37.3 | 0.00 | 0 | 0/8 |
| search-labels-あい | find-adapt | 6.69 | 40.8 | 0.00 | 0 | 0/8 |
| search-labels-あい | v45 | 6.13 | 36.4 | 0.00 | 0 | 0/8 |
| search-labels-done | DuckDB | 21.84 | 127.1 | 0.00 | 0 | 0/8 |
| search-labels-done | find-adapt16 | 3.97 | 25.3 | 0.00 | 0 | 0/8 |
| search-labels-done | find-adapt | 4.08 | 24.0 | 0.00 | 0 | 0/8 |
| search-labels-done | v45 | 4.06 | 24.5 | 0.00 | 0 | 0/8 |
| search-labels-state | DuckDB | 12.43 | 73.6 | 0.00 | 0 | 0/8 |
| search-labels-state | find-adapt16 | 4.21 | 25.1 | 0.00 | 0 | 0/8 |
| search-labels-state | find-adapt | 4.04 | 24.1 | 0.00 | 0 | 0/8 |
| search-labels-state | v45 | 4.58 | 27.1 | 0.00 | 0 | 0/8 |
| search-labels-pending | DuckDB | 10.94 | 62.3 | 0.00 | 0 | 0/8 |
| search-labels-pending | find-adapt16 | 3.21 | 20.2 | 0.00 | 0 | 0/8 |
| search-labels-pending | find-adapt | 3.29 | 20.2 | 0.00 | 0 | 0/8 |
| search-labels-pending | v45 | 3.50 | 22.5 | 0.00 | 0 | 0/8 |
| search-alternating-aac | DuckDB | 82.46 | 534.6 | 0.00 | 0 | 0/8 |
| search-alternating-aac | find-adapt16 | 5.64 | 28.0 | 0.00 | 0 | 0/8 |
| search-alternating-aac | find-adapt | 4.32 | 24.6 | 0.00 | 0 | 0/8 |
| search-alternating-aac | v45 | 5.48 | 28.6 | 0.00 | 0 | 0/8 |
| search-alternating-baa | DuckDB | 68.10 | 433.4 | 0.00 | 0 | 0/8 |
| search-alternating-baa | find-adapt16 | 4.88 | 26.9 | 0.00 | 0 | 0/8 |
| search-alternating-baa | find-adapt | 4.25 | 23.5 | 0.00 | 0 | 0/8 |
| search-alternating-baa | v45 | 53.20 | 322.1 | 0.00 | 0 | 0/8 |
| search-alternating-abababac | DuckDB | 70.76 | 446.8 | 0.00 | 0 | 0/8 |
| search-alternating-abababac | find-adapt16 | 5.52 | 30.7 | 0.00 | 0 | 0/8 |
| search-alternating-abababac | find-adapt | 4.33 | 23.0 | 0.00 | 0 | 0/8 |
| search-alternating-abababac | v45 | 66.18 | 399.7 | 0.00 | 0 | 0/8 |
| search-alternating-abac | DuckDB | 65.38 | 417.4 | 0.00 | 0 | 0/8 |
| search-alternating-abac | find-adapt16 | 4.62 | 25.1 | 0.00 | 0 | 0/8 |
| search-alternating-abac | find-adapt | 4.15 | 22.2 | 0.00 | 0 | 0/8 |
| search-alternating-abac | v45 | 52.92 | 315.0 | 0.00 | 0 | 0/8 |
| search-labels-dang | DuckDB | 22.29 | 129.1 | 0.00 | 0 | 0/8 |
| search-labels-dang | find-adapt16 | 4.14 | 24.9 | 0.00 | 0 | 0/8 |
| search-labels-dang | find-adapt | 3.39 | 21.7 | 0.00 | 0 | 0/8 |
| search-labels-dang | v45 | 3.99 | 23.7 | 0.00 | 0 | 0/8 |
| search-alternating-ababab | DuckDB | 10.33 | 50.4 | 0.00 | 0 | 0/8 |
| search-alternating-ababab | find-adapt16 | 3.75 | 20.9 | 0.00 | 0 | 0/8 |
| search-alternating-ababab | find-adapt | 3.66 | 20.3 | 0.00 | 0 | 0/8 |
| search-alternating-ababab | v45 | 3.47 | 18.8 | 0.00 | 0 | 0/8 |
| search-alternating-abababa | DuckDB | 9.98 | 49.0 | 0.00 | 0 | 0/8 |
| search-alternating-abababa | find-adapt16 | 3.44 | 18.4 | 0.00 | 0 | 0/8 |
| search-alternating-abababa | find-adapt | 3.43 | 18.3 | 0.00 | 0 | 0/8 |
| search-alternating-abababa | v45 | 3.38 | 17.9 | 0.00 | 0 | 0/8 |
| search-labels-ndind | DuckDB | 27.86 | 170.6 | 0.00 | 0 | 0/8 |
| search-labels-ndind | find-adapt16 | 4.10 | 26.8 | 0.00 | 0 | 0/8 |
| search-labels-ndind | find-adapt | 3.75 | 24.6 | 0.00 | 0 | 0/8 |
| search-labels-ndind | v45 | 10.04 | 74.1 | 0.00 | 0 | 0/8 |
| search-labels-peNdXng | DuckDB | 19.46 | 118.1 | 0.00 | 0 | 0/8 |
| search-labels-peNdXng | find-adapt16 | 3.58 | 23.6 | 0.00 | 0 | 0/8 |
| search-labels-peNdXng | find-adapt | 3.28 | 20.8 | 0.00 | 0 | 0/8 |
| search-labels-peNdXng | v45 | 10.13 | 75.5 | 0.00 | 0 | 0/8 |
| search-labels-penXing | DuckDB | 20.34 | 119.4 | 0.00 | 0 | 0/8 |
| search-labels-penXing | find-adapt16 | 3.69 | 23.8 | 0.00 | 0 | 0/8 |
| search-labels-penXing | find-adapt | 3.35 | 21.2 | 0.00 | 0 | 0/8 |
| search-labels-penXing | v45 | 10.23 | 75.8 | 0.00 | 0 | 0/8 |
| search-short-abaaaaac | DuckDB | 12.41 | 70.0 | 0.00 | 0 | 0/8 |
| search-short-abaaaaac | find-adapt16 | 2.35 | 12.3 | 0.00 | 0 | 0/8 |
| search-short-abaaaaac | find-adapt | 2.32 | 12.2 | 0.00 | 0 | 0/8 |
| search-short-abaaaaac | v45 | 6.12 | 35.3 | 0.00 | 0 | 0/8 |
| search-short-aca | DuckDB | 4.73 | 23.1 | 0.00 | 0 | 0/8 |
| search-short-aca | find-adapt16 | 1.83 | 9.2 | 0.00 | 0 | 0/8 |
| search-short-aca | find-adapt | 2.02 | 10.3 | 0.00 | 0 | 0/8 |
| search-short-aca | v45 | 1.76 | 8.8 | 0.00 | 0 | 0/8 |
| search-alternating-bbb | DuckDB | 65.37 | 388.8 | 0.00 | 0 | 0/8 |
| search-alternating-bbb | find-adapt16 | 4.60 | 24.9 | 0.00 | 0 | 0/8 |
| search-alternating-bbb | find-adapt | 4.22 | 22.2 | 0.00 | 0 | 0/8 |
| search-alternating-bbb | v45 | 4.41 | 24.1 | 0.00 | 0 | 0/8 |
| search-alternating-abaaab | DuckDB | 65.25 | 422.0 | 0.00 | 0 | 0/8 |
| search-alternating-abaaab | find-adapt16 | 4.80 | 26.0 | 0.00 | 0 | 0/8 |
| search-alternating-abaaab | find-adapt | 4.10 | 22.2 | 0.00 | 0 | 0/8 |
| search-alternating-abaaab | v45 | 53.44 | 319.4 | 0.00 | 0 | 0/8 |
| search-alternating-aaab | DuckDB | 67.94 | 422.4 | 0.00 | 0 | 0/8 |
| search-alternating-aaab | find-adapt16 | 4.94 | 27.9 | 0.00 | 0 | 0/8 |
| search-alternating-aaab | find-adapt | 4.35 | 23.4 | 0.00 | 0 | 0/8 |
| search-alternating-aaab | v45 | 4.56 | 25.5 | 0.00 | 0 | 0/8 |
| search-alternating-aaaaa | DuckDB | 64.61 | 408.2 | 0.00 | 0 | 0/8 |
| search-alternating-aaaaa | find-adapt16 | 4.64 | 25.1 | 0.00 | 0 | 0/8 |
| search-alternating-aaaaa | find-adapt | 4.11 | 22.1 | 0.00 | 0 | 0/8 |
| search-alternating-aaaaa | v45 | 4.53 | 25.0 | 0.00 | 0 | 0/8 |
| search-alternating-aaa | DuckDB | 65.56 | 392.0 | 0.00 | 0 | 0/8 |
| search-alternating-aaa | find-adapt16 | 4.60 | 24.9 | 0.00 | 0 | 0/8 |
| search-alternating-aaa | find-adapt | 4.05 | 21.9 | 0.00 | 0 | 0/8 |
| search-alternating-aaa | v45 | 4.41 | 23.8 | 0.00 | 0 | 0/8 |

[steps46](steps46-stats.csv)
