### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| mix-many | DuckDB | 12.20 | 68.1 | 0.00 | 0 | 0/8 |
| mix-many | tail-private | 18.17 | 111.7 | 0.00 | 0 | 0/8 |
| mix-many | tail-wide | 17.96 | 108.1 | 0.00 | 0 | 0/8 |
| mix-many | tail-mul | 17.69 | 107.7 | 0.00 | 0 | 0/8 |
| mix-low | DuckDB | 9.55 | 55.9 | 0.00 | 0 | 0/8 |
| mix-low | tail-private | 14.68 | 86.7 | 0.00 | 0 | 0/8 |
| mix-low | tail-wide | 14.65 | 87.0 | 0.00 | 0 | 0/8 |
| mix-low | tail-mul | 14.92 | 88.2 | 0.00 | 0 | 0/8 |
| mix-high | DuckDB | 12.67 | 73.5 | 0.00 | 0 | 0/8 |
| mix-high | tail-private | 16.92 | 93.0 | 0.00 | 0 | 0/8 |
| mix-high | tail-wide | 18.19 | 106.4 | 0.00 | 0 | 0/8 |
| mix-high | tail-mul | 16.17 | 94.1 | 0.00 | 0 | 0/8 |
| mix-both | DuckDB | 9.37 | 54.3 | 0.00 | 0 | 0/8 |
| mix-both | tail-private | 14.92 | 86.5 | 0.00 | 0 | 0/8 |
| mix-both | tail-wide | 14.84 | 87.8 | 0.00 | 0 | 0/8 |
| mix-both | tail-mul | 14.63 | 87.6 | 0.00 | 0 | 0/8 |
| mix-long | DuckDB | 27.60 | 151.9 | 0.00 | 0 | 0/8 |
| mix-long | tail-private | 25.33 | 163.8 | 0.00 | 0 | 0/8 |
| mix-long | tail-wide | 19.60 | 115.9 | 0.00 | 0 | 0/8 |
| mix-long | tail-mul | 19.51 | 117.7 | 0.00 | 0 | 0/8 |
| mix-dense | DuckDB | 7.06 | 31.1 | 0.00 | 0 | 0/8 |
| mix-dense | tail-private | 12.17 | 80.2 | 0.00 | 0 | 0/8 |
| mix-dense | tail-wide | 11.76 | 78.7 | 0.00 | 0 | 0/8 |
| mix-dense | tail-mul | 12.85 | 79.7 | 0.00 | 0 | 0/8 |
| self-dict-exact | DuckDB | 4.86 | 24.9 | 0.00 | 0 | 0/8 |
| self-dict-exact | tail-private | 2.20 | 12.3 | 0.00 | 0 | 0/8 |
| self-dict-exact | tail-wide | 1.98 | 12.2 | 0.00 | 0 | 0/8 |
| self-dict-exact | tail-mul | 2.11 | 12.4 | 0.00 | 0 | 0/8 |
| self-hot-exact | DuckDB | 17.17 | 108.3 | 0.00 | 0 | 0/8 |
| self-hot-exact | tail-private | 8.45 | 53.3 | 0.00 | 0 | 0/8 |
| self-hot-exact | tail-wide | 8.34 | 53.0 | 0.00 | 0 | 0/8 |
| self-hot-exact | tail-mul | 8.40 | 53.2 | 0.00 | 0 | 0/8 |
| self-spread-exact | DuckDB | 17.35 | 112.8 | 0.00 | 0 | 0/8 |
| self-spread-exact | tail-private | 8.49 | 53.3 | 0.00 | 0 | 0/8 |
| self-spread-exact | tail-wide | 8.62 | 54.9 | 0.00 | 0 | 0/8 |
| self-spread-exact | tail-mul | 8.36 | 53.0 | 0.00 | 0 | 0/8 |
| phrases8 | DuckDB | 35.66 | 224.2 | 0.00 | 0 | 0/8 |
| phrases8 | tail-private | 28.27 | 148.1 | 0.00 | 0 | 0/8 |
| phrases8 | tail-wide | 30.73 | 158.0 | 0.00 | 0 | 0/8 |
| phrases8 | tail-mul | 30.44 | 156.9 | 0.00 | 0 | 0/8 |
| top8 | DuckDB | 40.84 | 252.5 | 0.00 | 0 | 0/8 |
| top8 | tail-private | 33.18 | 159.3 | 0.00 | 0 | 0/8 |
| top8 | tail-wide | 36.15 | 180.7 | 0.00 | 0 | 0/8 |
| top8 | tail-mul | 36.23 | 179.6 | 0.00 | 0 | 0/8 |
| short-digits-group | DuckDB | 3.84 | 15.5 | 0.00 | 0 | 0/8 |
| short-digits-group | tail-private | 3.56 | 20.8 | 0.00 | 0 | 0/8 |
| short-digits-group | tail-wide | 3.66 | 22.0 | 0.00 | 0 | 0/8 |
| short-digits-group | tail-mul | 3.74 | 21.3 | 0.00 | 0 | 0/8 |
| short-le3-exact | DuckDB | 3.97 | 15.7 | 0.00 | 0 | 0/8 |
| short-le3-exact | tail-private | 4.97 | 27.9 | 0.00 | 0 | 0/8 |
| short-le3-exact | tail-wide | 5.34 | 30.4 | 0.00 | 0 | 0/8 |
| short-le3-exact | tail-mul | 5.25 | 31.3 | 0.00 | 0 | 0/8 |
| short-be3-group | DuckDB | 3.66 | 15.1 | 0.00 | 0 | 0/8 |
| short-be3-group | tail-private | 2.73 | 15.0 | 0.00 | 0 | 0/8 |
| short-be3-group | tail-wide | 2.58 | 15.1 | 0.00 | 0 | 0/8 |
| short-be3-group | tail-mul | 2.68 | 15.1 | 0.00 | 0 | 0/8 |
| short-utf8-exact | DuckDB | 3.56 | 14.3 | 0.00 | 0 | 0/8 |
| short-utf8-exact | tail-private | 2.33 | 12.5 | 0.00 | 0 | 0/8 |
| short-utf8-exact | tail-wide | 2.17 | 11.7 | 0.00 | 0 | 0/8 |
| short-utf8-exact | tail-mul | 2.36 | 13.0 | 0.00 | 0 | 0/8 |
| short-letters-exact | DuckDB | 3.49 | 14.0 | 0.00 | 0 | 0/8 |
| short-letters-exact | tail-private | 2.06 | 10.6 | 0.00 | 0 | 0/8 |
| short-letters-exact | tail-wide | 1.78 | 8.9 | 0.00 | 0 | 0/8 |
| short-letters-exact | tail-mul | 2.12 | 11.0 | 0.00 | 0 | 0/8 |
| short-variable-group | DuckDB | 4.30 | 18.8 | 0.00 | 0 | 0/8 |
| short-variable-group | tail-private | 4.67 | 29.0 | 0.00 | 0 | 0/8 |
| short-variable-group | tail-wide | 4.70 | 27.7 | 0.00 | 0 | 0/8 |
| short-variable-group | tail-mul | 4.97 | 29.6 | 0.00 | 0 | 0/8 |
| short-collisions-exact | DuckDB | 2.89 | 10.4 | 0.00 | 0 | 0/8 |
| short-collisions-exact | tail-private | 2.42 | 14.6 | 0.00 | 0 | 0/8 |
| short-collisions-exact | tail-wide | 2.42 | 14.8 | 0.00 | 0 | 0/8 |
| short-collisions-exact | tail-mul | 2.32 | 14.8 | 0.00 | 0 | 0/8 |

[width46c](width46c-stats.csv)
