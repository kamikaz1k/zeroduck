### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| self-spread-group | DuckDB | 24.57 | 151.3 | 0.00 | 0 | 0/15 |
| self-spread-group | gate-compact | 22.30 | 158.3 | 0.00 | 0 | 0/15 |
| self-spread-group | compact-rot | 16.68 | 104.9 | 0.00 | 0 | 0/15 |
| self-spread-group | compact-page | 19.31 | 117.6 | 0.00 | 0 | 0/15 |
| self-spread-group | gate-ready | 16.24 | 112.6 | 0.00 | 0 | 0/15 |
| self-hot-group | DuckDB | 24.54 | 151.0 | 0.00 | 0 | 0/15 |
| self-hot-group | gate-compact | 16.18 | 107.6 | 0.00 | 0 | 0/15 |
| self-hot-group | compact-rot | 14.93 | 101.4 | 0.00 | 0 | 0/15 |
| self-hot-group | compact-page | 13.46 | 86.5 | 0.00 | 0 | 0/15 |
| self-hot-group | gate-ready | 15.55 | 103.2 | 0.00 | 0 | 0/15 |
| self-dict-group | DuckDB | 8.04 | 38.9 | 0.00 | 0 | 0/15 |
| self-dict-group | gate-compact | 4.79 | 29.9 | 0.00 | 0 | 0/15 |
| self-dict-group | compact-rot | 4.94 | 28.2 | 0.00 | 0 | 0/15 |
| self-dict-group | compact-page | 5.18 | 29.0 | 0.00 | 0 | 0/15 |
| self-dict-group | gate-ready | 4.72 | 27.9 | 0.00 | 0 | 0/15 |
| self-many-group | DuckDB | 48.20 | 332.5 | 0.00 | 0 | 0/15 |
| self-many-group | gate-compact | 56.92 | 390.1 | 0.00 | 0 | 0/15 |
| self-many-group | compact-rot | 55.55 | 389.6 | 0.00 | 0 | 0/15 |
| self-many-group | compact-page | 55.91 | 379.0 | 0.00 | 0 | 0/15 |
| self-many-group | gate-ready | 56.25 | 382.6 | 0.00 | 0 | 0/15 |
| spread-dense-NONE-group | DuckDB | 23.40 | 148.5 | 0.00 | 0 | 0/15 |
| spread-dense-NONE-group | gate-compact | 26.14 | 191.3 | 0.00 | 0 | 0/15 |
| spread-dense-NONE-group | compact-rot | 18.45 | 126.0 | 0.00 | 0 | 0/15 |
| spread-dense-NONE-group | compact-page | 23.33 | 168.4 | 0.00 | 0 | 0/15 |
| spread-dense-NONE-group | gate-ready | 19.02 | 130.7 | 0.00 | 0 | 0/15 |
| spread-sparse-SNAPPY-group | DuckDB | 13.83 | 80.4 | 0.00 | 0 | 0/15 |
| spread-sparse-SNAPPY-group | gate-compact | 9.11 | 61.7 | 0.00 | 0 | 0/15 |
| spread-sparse-SNAPPY-group | compact-rot | 9.74 | 57.7 | 0.00 | 0 | 0/15 |
| spread-sparse-SNAPPY-group | compact-page | 9.95 | 61.1 | 0.00 | 0 | 0/15 |
| spread-sparse-SNAPPY-group | gate-ready | 9.60 | 63.7 | 0.00 | 0 | 0/15 |
| many-dense-NONE-group | DuckDB | 53.40 | 343.8 | 0.00 | 0 | 0/15 |
| many-dense-NONE-group | gate-compact | 87.80 | 616.3 | 0.00 | 0 | 0/15 |
| many-dense-NONE-group | compact-rot | 88.58 | 617.8 | 0.00 | 0 | 0/15 |
| many-dense-NONE-group | compact-page | 94.53 | 658.6 | 0.00 | 0 | 0/15 |
| many-dense-NONE-group | gate-ready | 92.93 | 646.4 | 0.00 | 0 | 0/15 |
| top8 | DuckDB | 54.03 | 355.7 | 0.00 | 0 | 0/15 |
| top8 | gate-compact | 36.34 | 196.9 | 0.00 | 0 | 0/15 |
| top8 | compact-rot | 38.91 | 202.1 | 0.00 | 0 | 0/15 |
| top8 | compact-page | 38.73 | 188.3 | 0.00 | 0 | 0/15 |
| top8 | gate-ready | 35.67 | 185.5 | 0.00 | 0 | 0/15 |
| phrases8 | DuckDB | 44.22 | 279.4 | 0.00 | 0 | 0/15 |
| phrases8 | gate-compact | 35.69 | 190.5 | 0.00 | 0 | 0/15 |
| phrases8 | compact-rot | 36.30 | 200.1 | 0.00 | 0 | 0/15 |
| phrases8 | compact-page | 33.92 | 212.2 | 0.00 | 0 | 0/15 |
| phrases8 | gate-ready | 35.64 | 189.6 | 0.00 | 0 | 0/15 |

[slot46-check-a](slot46-check-a-stats.csv)
