### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 61.71 | 252.9 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | gate-rank | 33.02 | 154.3 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | gate-both | 30.63 | 150.8 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | DuckDB | 830.55 | 6334.1 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | gate-rank | 585.23 | 4396.3 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | gate-both | 565.12 | 3952.9 | 0.00 | 0 | 0/12 |
| distinct-wide | DuckDB | 21.51 | 130.8 | 0.00 | 0 | 0/12 |
| distinct-wide | gate-rank | 18.44 | 123.0 | 0.00 | 0 | 0/12 |
| distinct-wide | gate-both | 15.82 | 94.5 | 0.00 | 0 | 0/12 |
| composite-wide | DuckDB | 33.27 | 182.5 | 0.00 | 0 | 0/12 |
| composite-wide | gate-rank | 49.23 | 294.7 | 0.00 | 0 | 0/12 |
| composite-wide | gate-both | 60.11 | 378.0 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | DuckDB | 57.79 | 399.1 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | gate-rank | 105.35 | 717.2 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | gate-both | 109.55 | 756.5 | 0.00 | 0 | 0/12 |
| exact-Title-8 | DuckDB | 222.35 | 1491.9 | 0.00 | 0 | 0/12 |
| exact-Title-8 | gate-rank | 150.13 | 940.1 | 0.00 | 0 | 0/12 |
| exact-Title-8 | gate-both | 148.13 | 936.3 | 0.00 | 0 | 0/12 |
| top8 | DuckDB | 70.13 | 454.4 | 0.00 | 0 | 0/12 |
| top8 | gate-rank | 41.85 | 232.9 | 0.00 | 0 | 0/12 |
| top8 | gate-both | 51.68 | 262.1 | 0.00 | 0 | 0/12 |
| report-Q14-100 | DuckDB | 1063.14 | 8237.8 | 2.06 | 0 | 8/12 |
| report-Q14-100 | gate-rank | 600.77 | 4330.1 | 0.00 | 0 | 4/12 |
| report-Q14-100 | gate-both | 707.15 | 5128.3 | 0.00 | 0 | 4/12 |
| report-Q15-100 | DuckDB | 770.64 | 5941.1 | 0.00 | 0 | 0/12 |
| report-Q15-100 | gate-rank | 602.33 | 4488.4 | 0.00 | 0 | 1/12 |
| report-Q15-100 | gate-both | 548.74 | 3861.2 | 0.00 | 0 | 1/12 |

[gk46cost](gk46cost-stats.csv)
