### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| phrases8 | DuckDB | 50.00 | 313.7 | 0.00 | 0 | 0/15 |
| phrases8 | compact-page | 40.35 | 235.2 | 0.00 | 0 | 0/15 |
| phrases8 | compact-rot | 36.00 | 190.7 | 0.00 | 0 | 0/15 |
| phrases8 | gate-compact | 38.40 | 211.4 | 0.00 | 0 | 0/15 |
| phrases8 | gate-ready | 34.36 | 180.5 | 0.00 | 0 | 0/15 |
| top8 | DuckDB | 47.87 | 294.9 | 0.00 | 0 | 0/15 |
| top8 | compact-page | 38.11 | 188.1 | 0.00 | 0 | 0/15 |
| top8 | compact-rot | 35.66 | 186.7 | 0.00 | 0 | 0/15 |
| top8 | gate-compact | 35.66 | 180.2 | 0.00 | 0 | 0/15 |
| top8 | gate-ready | 33.85 | 188.6 | 0.00 | 0 | 0/15 |
| many-dense-NONE-group | DuckDB | 62.32 | 417.6 | 0.00 | 0 | 0/15 |
| many-dense-NONE-group | compact-page | 106.97 | 759.3 | 0.00 | 0 | 0/15 |
| many-dense-NONE-group | compact-rot | 102.06 | 711.1 | 0.00 | 0 | 0/15 |
| many-dense-NONE-group | gate-compact | 107.80 | 765.3 | 0.00 | 0 | 0/15 |
| many-dense-NONE-group | gate-ready | 140.88 | 974.2 | 0.00 | 0 | 0/15 |
| spread-sparse-SNAPPY-group | DuckDB | 13.58 | 78.2 | 0.00 | 0 | 0/15 |
| spread-sparse-SNAPPY-group | compact-page | 9.09 | 57.3 | 0.00 | 0 | 0/15 |
| spread-sparse-SNAPPY-group | compact-rot | 8.98 | 56.2 | 0.00 | 0 | 0/15 |
| spread-sparse-SNAPPY-group | gate-compact | 9.23 | 61.0 | 0.00 | 0 | 0/15 |
| spread-sparse-SNAPPY-group | gate-ready | 9.52 | 61.0 | 0.00 | 0 | 0/15 |
| spread-dense-NONE-group | DuckDB | 23.09 | 156.3 | 0.00 | 0 | 0/15 |
| spread-dense-NONE-group | compact-page | 19.73 | 130.1 | 0.00 | 0 | 0/15 |
| spread-dense-NONE-group | compact-rot | 19.14 | 127.6 | 0.00 | 0 | 0/15 |
| spread-dense-NONE-group | gate-compact | 21.18 | 149.5 | 0.00 | 0 | 0/15 |
| spread-dense-NONE-group | gate-ready | 20.42 | 137.4 | 0.00 | 0 | 0/15 |
| self-many-group | DuckDB | 53.73 | 362.2 | 0.00 | 0 | 0/15 |
| self-many-group | compact-page | 68.70 | 479.9 | 0.00 | 0 | 0/15 |
| self-many-group | compact-rot | 58.60 | 413.1 | 0.00 | 0 | 0/15 |
| self-many-group | gate-compact | 55.82 | 387.9 | 0.00 | 0 | 0/15 |
| self-many-group | gate-ready | 59.66 | 397.4 | 0.00 | 0 | 0/15 |
| self-dict-group | DuckDB | 7.22 | 38.6 | 0.00 | 0 | 0/15 |
| self-dict-group | compact-page | 4.96 | 29.3 | 0.00 | 0 | 0/15 |
| self-dict-group | compact-rot | 4.93 | 28.0 | 0.00 | 0 | 0/15 |
| self-dict-group | gate-compact | 4.80 | 29.7 | 0.00 | 0 | 0/15 |
| self-dict-group | gate-ready | 4.77 | 28.6 | 0.00 | 0 | 0/15 |
| self-hot-group | DuckDB | 25.44 | 163.8 | 0.00 | 0 | 0/15 |
| self-hot-group | compact-page | 13.36 | 87.8 | 0.00 | 0 | 0/15 |
| self-hot-group | compact-rot | 15.05 | 100.3 | 0.00 | 0 | 0/15 |
| self-hot-group | gate-compact | 15.61 | 105.5 | 0.00 | 0 | 0/15 |
| self-hot-group | gate-ready | 15.79 | 107.0 | 0.00 | 0 | 0/15 |
| self-spread-group | DuckDB | 30.92 | 174.4 | 0.00 | 0 | 0/15 |
| self-spread-group | compact-page | 25.80 | 142.8 | 0.00 | 0 | 0/15 |
| self-spread-group | compact-rot | 28.79 | 154.5 | 0.00 | 0 | 0/15 |
| self-spread-group | gate-compact | 28.25 | 175.5 | 0.00 | 0 | 0/15 |
| self-spread-group | gate-ready | 25.59 | 139.9 | 0.00 | 0 | 0/15 |

[slot46-check-b](slot46-check-b-stats.csv)
