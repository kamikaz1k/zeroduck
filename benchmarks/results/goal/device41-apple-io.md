### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q2 count | DuckDB | 45.90 | 208.7 | 0.00 | 0 | 0/5 |
| Q2 count | file-device | 23.05 | 39.7 | 0.00 | 527 | 0/5 |
| Q2 count | file-grain | 18.42 | 36.4 | 0.00 | 481 | 0/5 |
| Q2 count | file-seq | 20.38 | 38.5 | 0.00 | 533 | 0/5 |
| Q2 count | v41 | 15.96 | 35.3 | 0.00 | 479 | 0/5 |
| Q8 grouped count | DuckDB | 42.71 | 198.3 | 0.00 | 0 | 0/5 |
| Q8 grouped count | file-device | 19.67 | 33.3 | 0.00 | 525 | 0/5 |
| Q8 grouped count | file-grain | 17.53 | 32.3 | 0.00 | 482 | 0/5 |
| Q8 grouped count | file-seq | 19.64 | 33.9 | 0.00 | 526 | 0/5 |
| Q8 grouped count | v41 | 15.72 | 31.0 | 0.00 | 485 | 0/5 |
| Q37 URL ranking | DuckDB | 86.99 | 243.2 | 0.00 | 0 | 0/5 |
| Q37 URL ranking | file-device | 39.36 | 137.0 | 0.00 | 312 | 0/5 |
| Q37 URL ranking | file-grain | 41.68 | 141.9 | 0.00 | 306 | 0/5 |
| Q37 URL ranking | file-seq | 42.26 | 138.4 | 0.00 | 475 | 0/5 |
| Q37 URL ranking | v41 | 114.05 | 196.4 | 0.00 | 5805 | 0/5 |
| Q38 Title ranking | DuckDB | 43.77 | 151.4 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | file-device | 21.81 | 59.8 | 0.00 | 257 | 0/5 |
| Q38 Title ranking | file-grain | 22.34 | 62.8 | 0.00 | 255 | 0/5 |
| Q38 Title ranking | file-seq | 23.25 | 63.7 | 0.00 | 304 | 0/5 |
| Q38 Title ranking | v41 | 39.40 | 72.1 | 0.00 | 1468 | 0/5 |
| users8 | DuckDB | 31.43 | 157.9 | 0.00 | 0 | 0/5 |
| users8 | file-device | 16.10 | 56.9 | 0.00 | 59 | 0/5 |
| users8 | file-grain | 14.56 | 57.3 | 0.00 | 54 | 0/5 |
| users8 | file-seq | 14.67 | 54.5 | 0.00 | 167 | 0/5 |
| users8 | v41 | 57.13 | 86.9 | 0.00 | 3444 | 0/5 |
| phrases8 | DuckDB | 45.44 | 243.8 | 0.00 | 0 | 0/5 |
| phrases8 | file-device | 37.32 | 179.0 | 0.00 | 65 | 0/5 |
| phrases8 | file-grain | 36.92 | 175.8 | 0.00 | 61 | 0/5 |
| phrases8 | file-seq | 40.40 | 173.7 | 0.00 | 319 | 0/5 |
| phrases8 | v41 | 136.90 | 240.8 | 0.00 | 7990 | 0/5 |
| top8 | DuckDB | 49.27 | 259.7 | 0.00 | 0 | 0/5 |
| top8 | file-device | 42.26 | 185.7 | 0.00 | 65 | 0/5 |
| top8 | file-grain | 41.76 | 186.9 | 0.00 | 60 | 0/5 |
| top8 | file-seq | 43.75 | 180.1 | 0.00 | 318 | 0/5 |
| top8 | v41 | 141.08 | 246.2 | 0.00 | 7989 | 0/5 |
| urlraw8 | DuckDB | 130.68 | 581.3 | 0.00 | 0 | 0/5 |
| urlraw8 | file-device | 38.14 | 76.7 | 0.00 | 594 | 0/5 |
| urlraw8 | file-grain | 37.57 | 77.7 | 0.00 | 591 | 0/5 |
| urlraw8 | file-seq | 40.47 | 68.6 | 0.00 | 832 | 0/5 |
| urlraw8 | v41 | 178.04 | 141.2 | 0.00 | 9234 | 0/5 |
| titleraw8 | DuckDB | 319.76 | 1761.4 | 0.00 | 0 | 0/5 |
| titleraw8 | file-device | 83.42 | 267.9 | 0.00 | 562 | 0/5 |
| titleraw8 | file-grain | 83.84 | 309.6 | 0.00 | 534 | 0/5 |
| titleraw8 | file-seq | 102.35 | 277.1 | 0.00 | 1669 | 0/5 |
| titleraw8 | v41 | 720.21 | 759.3 | 0.00 | 44462 | 0/5 |
| google8 | DuckDB | 160.29 | 835.1 | 0.00 | 0 | 0/5 |
| google8 | file-device | 77.82 | 323.2 | 0.00 | 318 | 0/5 |
| google8 | file-grain | 86.23 | 338.2 | 0.00 | 351 | 0/5 |
| google8 | file-seq | 92.86 | 313.5 | 0.00 | 1537 | 0/5 |
| google8 | v41 | 700.68 | 806.5 | 0.00 | 46244 | 0/5 |

[device41-apple](device41-apple-stats.csv)
