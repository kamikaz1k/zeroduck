### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| short-be2-group | DuckDB | 5.26 | 21.3 | 0.00 | 0 | 0/9 |
| short-be2-group | gate-narrow | 3.65 | 18.2 | 0.00 | 0 | 0/9 |
| short-be2-group | gate-ready | 3.82 | 18.4 | 0.00 | 0 | 0/9 |
| short-le2-exact | DuckDB | 5.91 | 22.7 | 0.00 | 0 | 0/9 |
| short-le2-exact | gate-narrow | 2.54 | 9.9 | 0.00 | 0 | 0/9 |
| short-le2-exact | gate-ready | 2.95 | 11.7 | 0.00 | 0 | 0/9 |
| short-be3-exact | DuckDB | 5.73 | 20.7 | 0.00 | 0 | 0/9 |
| short-be3-exact | gate-narrow | 3.02 | 11.2 | 0.00 | 0 | 0/9 |
| short-be3-exact | gate-ready | 3.08 | 10.6 | 0.00 | 0 | 0/9 |
| short-le3-group | DuckDB | 4.75 | 18.9 | 0.00 | 0 | 0/9 |
| short-le3-group | gate-narrow | 3.42 | 18.2 | 0.00 | 0 | 0/9 |
| short-le3-group | gate-ready | 6.84 | 42.4 | 0.00 | 0 | 0/9 |
| short-single-group | DuckDB | 4.68 | 13.4 | 0.00 | 0 | 0/9 |
| short-single-group | gate-narrow | 2.61 | 10.6 | 0.00 | 0 | 0/9 |
| short-single-group | gate-ready | 2.50 | 10.2 | 0.00 | 0 | 0/9 |
| short-letters-group | DuckDB | 4.59 | 18.2 | 0.00 | 0 | 0/9 |
| short-letters-group | gate-narrow | 3.41 | 17.8 | 0.00 | 0 | 0/9 |
| short-letters-group | gate-ready | 3.58 | 20.1 | 0.00 | 0 | 0/9 |
| short-variable-group | DuckDB | 5.99 | 23.2 | 0.00 | 0 | 0/9 |
| short-variable-group | gate-narrow | 5.93 | 33.4 | 0.00 | 0 | 0/9 |
| short-variable-group | gate-ready | 6.10 | 31.1 | 0.00 | 0 | 0/9 |
| short-utf8-exact | DuckDB | 4.16 | 16.3 | 0.00 | 0 | 0/9 |
| short-utf8-exact | gate-narrow | 2.94 | 14.0 | 0.00 | 0 | 0/9 |
| short-utf8-exact | gate-ready | 2.73 | 13.7 | 0.00 | 0 | 0/9 |
| short-digits-group | DuckDB | 4.79 | 18.1 | 0.00 | 0 | 0/9 |
| short-digits-group | gate-narrow | 4.57 | 23.8 | 0.00 | 0 | 0/9 |
| short-digits-group | gate-ready | 4.59 | 23.5 | 0.00 | 0 | 0/9 |
| short-be5-group | DuckDB | 4.78 | 18.8 | 0.00 | 0 | 0/9 |
| short-be5-group | gate-narrow | 3.62 | 18.9 | 0.00 | 0 | 0/9 |
| short-be5-group | gate-ready | 3.90 | 16.6 | 0.00 | 0 | 0/9 |
| short-le7-exact | DuckDB | 4.75 | 18.6 | 0.00 | 0 | 0/9 |
| short-le7-exact | gate-narrow | 5.69 | 28.8 | 0.00 | 0 | 0/9 |
| short-le7-exact | gate-ready | 6.01 | 29.7 | 0.00 | 0 | 0/9 |
| self-spread-group | DuckDB | 21.72 | 141.8 | 0.00 | 0 | 0/9 |
| self-spread-group | gate-narrow | 16.00 | 108.1 | 0.00 | 0 | 0/9 |
| self-spread-group | gate-ready | 15.86 | 109.1 | 0.00 | 0 | 0/9 |
| mix-long | DuckDB | 19.00 | 108.5 | 0.00 | 0 | 0/9 |
| mix-long | gate-narrow | 21.43 | 134.5 | 0.00 | 0 | 0/9 |
| mix-long | gate-ready | 19.05 | 114.4 | 0.00 | 0 | 0/9 |
| mix-dense | DuckDB | 6.07 | 28.6 | 0.00 | 0 | 0/9 |
| mix-dense | gate-narrow | 12.04 | 76.5 | 0.00 | 0 | 0/9 |
| mix-dense | gate-ready | 12.23 | 78.1 | 0.00 | 0 | 0/9 |
| mix-high | DuckDB | 13.75 | 81.4 | 0.00 | 0 | 0/9 |
| mix-high | gate-narrow | 21.92 | 142.4 | 0.00 | 0 | 0/9 |
| mix-high | gate-ready | 31.88 | 121.1 | 0.00 | 0 | 0/9 |
| mix-many | DuckDB | 13.71 | 76.2 | 0.00 | 0 | 0/9 |
| mix-many | gate-narrow | 21.27 | 122.2 | 0.00 | 0 | 0/9 |
| mix-many | gate-ready | 25.13 | 145.1 | 0.00 | 0 | 0/9 |
| exact-MobilePhoneModel-8 | DuckDB | 6.10 | 29.0 | 0.00 | 0 | 0/9 |
| exact-MobilePhoneModel-8 | gate-narrow | 1.68 | 6.0 | 0.00 | 0 | 0/9 |
| exact-MobilePhoneModel-8 | gate-ready | 1.73 | 6.6 | 0.00 | 0 | 0/9 |
| exact-Title-8 | DuckDB | 255.36 | 1743.7 | 0.00 | 0 | 0/9 |
| exact-Title-8 | gate-narrow | 272.25 | 1569.5 | 0.00 | 0 | 0/9 |
| exact-Title-8 | gate-ready | 260.41 | 1744.1 | 0.00 | 0 | 0/9 |
| phrases8 | DuckDB | 46.71 | 283.2 | 0.00 | 0 | 0/9 |
| phrases8 | gate-narrow | 31.94 | 185.9 | 0.00 | 0 | 0/9 |
| phrases8 | gate-ready | 36.41 | 206.9 | 0.00 | 0 | 0/9 |
| top8 | DuckDB | 64.70 | 423.5 | 0.00 | 0 | 0/9 |
| top8 | gate-narrow | 43.65 | 259.8 | 0.00 | 0 | 0/9 |
| top8 | gate-ready | 138.10 | 854.4 | 0.00 | 0 | 0/9 |
| report-Q11-8 | DuckDB | 16.83 | 86.7 | 0.00 | 0 | 0/9 |
| report-Q11-8 | gate-narrow | 11.82 | 57.5 | 0.00 | 0 | 0/9 |
| report-Q11-8 | gate-ready | 11.52 | 56.7 | 0.00 | 0 | 0/9 |
| report-Q15-8 | DuckDB | 69.08 | 463.4 | 0.00 | 0 | 0/9 |
| report-Q15-8 | gate-narrow | 62.74 | 325.7 | 0.00 | 0 | 0/9 |
| report-Q15-8 | gate-ready | 67.83 | 389.2 | 0.00 | 0 | 0/9 |

[narrow46-a](narrow46-a-stats.csv)
