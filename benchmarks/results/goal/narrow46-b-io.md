### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q15-8 | DuckDB | 86.53 | 563.1 | 0.00 | 0 | 0/9 |
| report-Q15-8 | gate-narrow | 84.62 | 499.6 | 0.00 | 0 | 0/9 |
| report-Q15-8 | gate-ready | 71.93 | 405.9 | 0.00 | 0 | 0/9 |
| report-Q11-8 | DuckDB | 15.94 | 80.6 | 0.00 | 0 | 0/9 |
| report-Q11-8 | gate-narrow | 10.75 | 54.0 | 0.00 | 0 | 0/9 |
| report-Q11-8 | gate-ready | 13.11 | 57.8 | 0.00 | 0 | 0/9 |
| top8 | DuckDB | 67.09 | 427.4 | 0.00 | 0 | 0/9 |
| top8 | gate-narrow | 61.49 | 297.5 | 0.00 | 0 | 0/9 |
| top8 | gate-ready | 49.26 | 284.7 | 0.00 | 0 | 0/9 |
| phrases8 | DuckDB | 52.41 | 322.2 | 0.00 | 0 | 0/9 |
| phrases8 | gate-narrow | 37.93 | 221.3 | 0.00 | 0 | 0/9 |
| phrases8 | gate-ready | 55.17 | 336.0 | 0.00 | 0 | 0/9 |
| exact-Title-8 | DuckDB | 1079.01 | 7497.3 | 0.00 | 0 | 0/9 |
| exact-Title-8 | gate-narrow | 842.49 | 6216.3 | 0.00 | 0 | 0/9 |
| exact-Title-8 | gate-ready | 566.71 | 4135.2 | 0.00 | 0 | 0/9 |
| exact-MobilePhoneModel-8 | DuckDB | 25.94 | 105.3 | 0.00 | 0 | 0/9 |
| exact-MobilePhoneModel-8 | gate-narrow | 9.05 | 20.9 | 0.00 | 0 | 0/9 |
| exact-MobilePhoneModel-8 | gate-ready | 7.20 | 14.3 | 0.00 | 0 | 0/9 |
| mix-many | DuckDB | 59.02 | 216.0 | 0.00 | 0 | 0/9 |
| mix-many | gate-narrow | 195.45 | 1260.9 | 0.00 | 0 | 0/9 |
| mix-many | gate-ready | 528.34 | 3855.7 | 0.00 | 0 | 0/9 |
| mix-high | DuckDB | 25.30 | 104.8 | 0.00 | 0 | 0/9 |
| mix-high | gate-narrow | 235.82 | 1822.6 | 0.00 | 0 | 0/9 |
| mix-high | gate-ready | 99.62 | 736.7 | 0.00 | 0 | 0/9 |
| mix-dense | DuckDB | 6.95 | 34.7 | 0.00 | 0 | 0/9 |
| mix-dense | gate-narrow | 16.89 | 109.3 | 0.00 | 0 | 0/9 |
| mix-dense | gate-ready | 18.97 | 129.1 | 0.00 | 0 | 0/9 |
| mix-long | DuckDB | 21.20 | 122.9 | 0.00 | 0 | 0/9 |
| mix-long | gate-narrow | 23.45 | 131.2 | 0.00 | 0 | 0/9 |
| mix-long | gate-ready | 29.65 | 199.2 | 0.00 | 0 | 0/9 |
| self-spread-group | DuckDB | 40.13 | 245.2 | 0.00 | 0 | 0/9 |
| self-spread-group | gate-narrow | 23.22 | 171.1 | 0.00 | 0 | 0/9 |
| self-spread-group | gate-ready | 20.19 | 129.1 | 0.00 | 0 | 0/9 |
| short-le7-exact | DuckDB | 10.78 | 37.2 | 0.00 | 0 | 0/9 |
| short-le7-exact | gate-narrow | 48.26 | 352.1 | 0.00 | 0 | 0/9 |
| short-le7-exact | gate-ready | 10.87 | 72.6 | 0.00 | 0 | 0/9 |
| short-be5-group | DuckDB | 6.84 | 25.7 | 0.00 | 0 | 0/9 |
| short-be5-group | gate-narrow | 4.93 | 20.6 | 0.00 | 0 | 0/9 |
| short-be5-group | gate-ready | 4.17 | 21.9 | 0.00 | 0 | 0/9 |
| short-digits-group | DuckDB | 6.96 | 25.3 | 0.00 | 0 | 0/9 |
| short-digits-group | gate-narrow | 6.70 | 29.5 | 0.00 | 0 | 0/9 |
| short-digits-group | gate-ready | 7.96 | 37.2 | 0.00 | 0 | 0/9 |
| short-utf8-exact | DuckDB | 7.82 | 25.2 | 0.00 | 0 | 0/9 |
| short-utf8-exact | gate-narrow | 4.77 | 16.4 | 0.00 | 0 | 0/9 |
| short-utf8-exact | gate-ready | 3.67 | 15.4 | 0.00 | 0 | 0/9 |
| short-variable-group | DuckDB | 10.21 | 38.7 | 0.00 | 0 | 0/9 |
| short-variable-group | gate-narrow | 34.40 | 245.6 | 0.00 | 0 | 0/9 |
| short-variable-group | gate-ready | 55.12 | 421.6 | 0.00 | 0 | 0/9 |
| short-letters-group | DuckDB | 8.42 | 29.8 | 0.00 | 0 | 0/9 |
| short-letters-group | gate-narrow | 7.05 | 22.3 | 0.00 | 0 | 0/9 |
| short-letters-group | gate-ready | 5.71 | 31.2 | 0.00 | 0 | 0/9 |
| short-single-group | DuckDB | 5.48 | 18.5 | 0.00 | 0 | 0/9 |
| short-single-group | gate-narrow | 3.00 | 11.3 | 0.00 | 0 | 0/9 |
| short-single-group | gate-ready | 2.92 | 11.5 | 0.00 | 0 | 0/9 |
| short-le3-group | DuckDB | 6.25 | 22.7 | 0.00 | 0 | 0/9 |
| short-le3-group | gate-narrow | 4.21 | 17.5 | 0.00 | 0 | 0/9 |
| short-le3-group | gate-ready | 8.77 | 39.8 | 0.00 | 0 | 0/9 |
| short-be3-exact | DuckDB | 6.79 | 24.1 | 0.00 | 0 | 0/9 |
| short-be3-exact | gate-narrow | 3.52 | 13.0 | 0.00 | 0 | 0/9 |
| short-be3-exact | gate-ready | 3.57 | 14.0 | 0.00 | 0 | 0/9 |
| short-le2-exact | DuckDB | 9.13 | 28.8 | 0.00 | 0 | 0/9 |
| short-le2-exact | gate-narrow | 5.87 | 19.2 | 0.00 | 0 | 0/9 |
| short-le2-exact | gate-ready | 5.92 | 18.0 | 0.00 | 0 | 0/9 |
| short-be2-group | DuckDB | 11.93 | 33.3 | 0.00 | 0 | 0/9 |
| short-be2-group | gate-narrow | 11.06 | 32.4 | 0.00 | 0 | 0/9 |
| short-be2-group | gate-ready | 7.61 | 30.0 | 0.00 | 0 | 0/9 |

[narrow46-b](narrow46-b-stats.csv)
