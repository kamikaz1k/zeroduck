### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q2 count | DuckDB | 58.16 | 295.1 | 0.00 | 0 | 0/5 |
| Q2 count | file-device | 21.65 | 40.8 | 0.00 | 527 | 0/5 |
| Q2 count | file-grain | 21.07 | 41.4 | 0.00 | 478 | 0/5 |
| Q2 count | file-seq | 22.42 | 41.5 | 0.00 | 526 | 0/5 |
| Q2 count | v41 | 21.20 | 41.5 | 0.00 | 477 | 0/5 |
| Q8 grouped count | DuckDB | 54.90 | 271.4 | 0.00 | 0 | 0/5 |
| Q8 grouped count | file-device | 23.62 | 37.7 | 0.00 | 526 | 0/5 |
| Q8 grouped count | file-grain | 18.95 | 36.9 | 0.00 | 482 | 0/5 |
| Q8 grouped count | file-seq | 22.98 | 38.0 | 0.00 | 526 | 0/5 |
| Q8 grouped count | v41 | 18.85 | 37.3 | 0.00 | 483 | 0/5 |
| Q37 URL ranking | DuckDB | 106.66 | 331.8 | 0.00 | 0 | 0/5 |
| Q37 URL ranking | file-device | 41.48 | 154.9 | 0.00 | 312 | 0/5 |
| Q37 URL ranking | file-grain | 42.47 | 144.9 | 0.00 | 303 | 0/5 |
| Q37 URL ranking | file-seq | 49.24 | 152.0 | 0.00 | 476 | 0/5 |
| Q37 URL ranking | v41 | 121.97 | 217.5 | 0.00 | 5803 | 0/5 |
| Q38 Title ranking | DuckDB | 64.40 | 196.5 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | file-device | 22.57 | 65.4 | 0.00 | 261 | 0/5 |
| Q38 Title ranking | file-grain | 23.16 | 68.4 | 0.00 | 258 | 0/5 |
| Q38 Title ranking | file-seq | 24.09 | 65.1 | 0.00 | 307 | 0/5 |
| Q38 Title ranking | v41 | 43.91 | 77.3 | 0.00 | 1466 | 0/5 |
| users8 | DuckDB | 39.15 | 216.8 | 0.00 | 0 | 0/5 |
| users8 | file-device | 14.70 | 52.7 | 0.00 | 56 | 0/5 |
| users8 | file-grain | 14.53 | 51.8 | 0.00 | 54 | 0/5 |
| users8 | file-seq | 15.74 | 52.7 | 0.00 | 168 | 0/5 |
| users8 | v41 | 58.48 | 90.5 | 0.00 | 3444 | 0/5 |
| phrases8 | DuckDB | 67.09 | 370.1 | 0.00 | 0 | 0/5 |
| phrases8 | file-device | 41.30 | 188.5 | 0.00 | 65 | 0/5 |
| phrases8 | file-grain | 41.19 | 194.6 | 0.00 | 68 | 0/5 |
| phrases8 | file-seq | 48.26 | 184.5 | 0.00 | 317 | 0/5 |
| phrases8 | v41 | 150.58 | 270.1 | 0.00 | 7989 | 0/5 |
| top8 | DuckDB | 69.96 | 399.1 | 0.00 | 0 | 0/5 |
| top8 | file-device | 44.97 | 197.8 | 0.00 | 61 | 0/5 |
| top8 | file-grain | 47.38 | 199.6 | 0.00 | 60 | 0/5 |
| top8 | file-seq | 51.27 | 189.3 | 0.00 | 318 | 0/5 |
| top8 | v41 | 156.26 | 275.8 | 0.00 | 7991 | 0/5 |
| urlraw8 | DuckDB | 203.53 | 988.5 | 0.00 | 0 | 0/5 |
| urlraw8 | file-device | 41.42 | 73.4 | 0.00 | 597 | 0/5 |
| urlraw8 | file-grain | 41.08 | 71.5 | 0.00 | 596 | 0/5 |
| urlraw8 | file-seq | 42.54 | 71.9 | 0.00 | 831 | 0/5 |
| urlraw8 | v41 | 209.22 | 173.2 | 0.00 | 9233 | 0/5 |
| titleraw8 | DuckDB | 470.87 | 2522.1 | 0.00 | 0 | 0/5 |
| titleraw8 | file-device | 92.54 | 300.0 | 0.00 | 554 | 0/5 |
| titleraw8 | file-grain | 90.76 | 299.0 | 0.00 | 556 | 0/5 |
| titleraw8 | file-seq | 108.17 | 281.1 | 0.00 | 1664 | 0/5 |
| titleraw8 | v41 | 723.46 | 848.6 | 0.00 | 44429 | 0/5 |
| google8 | DuckDB | 228.43 | 1277.1 | 0.00 | 0 | 0/5 |
| google8 | file-device | 83.57 | 317.5 | 0.00 | 335 | 0/5 |
| google8 | file-grain | 82.60 | 322.4 | 0.00 | 356 | 0/5 |
| google8 | file-seq | 97.25 | 317.4 | 0.00 | 1537 | 0/5 |
| google8 | v41 | 735.53 | 911.5 | 0.00 | 46246 | 0/5 |

[device41-control](device41-control-stats.csv)
