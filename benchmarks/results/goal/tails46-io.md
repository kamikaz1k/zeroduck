### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 55.94 | 210.0 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | tail-mul | 26.93 | 129.2 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | tail-pack | 27.46 | 126.9 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | v45 | 27.00 | 124.3 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | DuckDB | 31.79 | 132.6 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | tail-mul | 12.21 | 55.3 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | tail-pack | 12.42 | 56.5 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | v45 | 12.57 | 55.8 | 0.00 | 0 | 0/8 |
| mix-many | DuckDB | 27.26 | 145.3 | 0.00 | 0 | 0/8 |
| mix-many | tail-mul | 23.95 | 151.5 | 0.00 | 0 | 0/8 |
| mix-many | tail-pack | 24.83 | 154.5 | 0.00 | 0 | 0/8 |
| mix-many | v45 | 5389.25 | 41076.3 | 0.00 | 0 | 0/8 |
| mix-high | DuckDB | 10.76 | 58.9 | 0.00 | 0 | 0/8 |
| mix-high | tail-mul | 14.46 | 85.9 | 0.00 | 0 | 0/8 |
| mix-high | tail-pack | 15.08 | 89.9 | 0.00 | 0 | 0/8 |
| mix-high | v45 | 14.64 | 87.7 | 0.00 | 0 | 0/8 |
| mix-long | DuckDB | 17.09 | 95.8 | 0.00 | 0 | 0/8 |
| mix-long | tail-mul | 15.68 | 92.5 | 0.00 | 0 | 0/8 |
| mix-long | tail-pack | 15.83 | 91.2 | 0.00 | 0 | 0/8 |
| mix-long | v45 | 16.96 | 94.9 | 0.00 | 0 | 0/8 |
| mix-low | DuckDB | 10.91 | 64.1 | 0.00 | 0 | 0/8 |
| mix-low | tail-mul | 15.45 | 92.0 | 0.00 | 0 | 0/8 |
| mix-low | tail-pack | 15.90 | 93.7 | 0.00 | 0 | 0/8 |
| mix-low | v45 | 15.24 | 89.6 | 0.00 | 0 | 0/8 |
| mix-dense | DuckDB | 5.45 | 25.1 | 0.00 | 0 | 0/8 |
| mix-dense | tail-mul | 10.26 | 66.3 | 0.00 | 0 | 0/8 |
| mix-dense | tail-pack | 10.08 | 66.4 | 0.00 | 0 | 0/8 |
| mix-dense | v45 | 10.12 | 66.1 | 0.00 | 0 | 0/8 |
| mix-both | DuckDB | 9.82 | 55.7 | 0.00 | 0 | 0/8 |
| mix-both | tail-mul | 14.36 | 84.1 | 0.00 | 0 | 0/8 |
| mix-both | tail-pack | 14.37 | 86.1 | 0.00 | 0 | 0/8 |
| mix-both | v45 | 14.29 | 84.2 | 0.00 | 0 | 0/8 |
| composite-wide | DuckDB | 19.11 | 115.5 | 0.00 | 0 | 0/8 |
| composite-wide | tail-mul | 33.11 | 192.0 | 0.00 | 0 | 0/8 |
| composite-wide | tail-pack | 32.42 | 186.3 | 0.00 | 0 | 0/8 |
| composite-wide | v45 | 32.80 | 194.8 | 0.00 | 0 | 0/8 |
| self-dict-group | DuckDB | 6.17 | 29.8 | 0.00 | 0 | 0/8 |
| self-dict-group | tail-mul | 3.58 | 23.5 | 0.00 | 0 | 0/8 |
| self-dict-group | tail-pack | 4.27 | 27.6 | 0.00 | 0 | 0/8 |
| self-dict-group | v45 | 3.55 | 23.4 | 0.00 | 0 | 0/8 |
| self-hot-group | DuckDB | 19.47 | 127.6 | 0.00 | 0 | 0/8 |
| self-hot-group | tail-mul | 14.20 | 98.2 | 0.00 | 0 | 0/8 |
| self-hot-group | tail-pack | 14.46 | 97.5 | 0.00 | 0 | 0/8 |
| self-hot-group | v45 | 13.96 | 96.1 | 0.00 | 0 | 0/8 |
| self-spread-group | DuckDB | 18.87 | 114.2 | 0.00 | 0 | 0/8 |
| self-spread-group | tail-mul | 12.54 | 86.4 | 0.00 | 0 | 0/8 |
| self-spread-group | tail-pack | 12.22 | 82.0 | 0.00 | 0 | 0/8 |
| self-spread-group | v45 | 12.40 | 86.2 | 0.00 | 0 | 0/8 |
| phrases8 | DuckDB | 36.00 | 223.1 | 0.00 | 0 | 0/8 |
| phrases8 | tail-mul | 30.55 | 157.5 | 0.00 | 0 | 0/8 |
| phrases8 | tail-pack | 30.20 | 160.4 | 0.00 | 0 | 0/8 |
| phrases8 | v45 | 30.28 | 157.0 | 0.00 | 0 | 0/8 |
| top8 | DuckDB | 38.57 | 248.2 | 0.00 | 0 | 0/8 |
| top8 | tail-mul | 35.34 | 165.7 | 0.00 | 0 | 0/8 |
| top8 | tail-pack | 35.80 | 176.0 | 0.00 | 0 | 0/8 |
| top8 | v45 | 36.45 | 169.8 | 0.00 | 0 | 0/8 |

[tails46](tails46-stats.csv)
