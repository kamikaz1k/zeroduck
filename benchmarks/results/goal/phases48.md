## Finishing times of scan and reduction workers

Medians over 8 instrumented calls after one warmup. All outputs agreed with DuckDB and the uninstrumented reader. Each producer records its last file open and its completion in a private slot. A reducer can reuse the same slot after all producers have exited. Times cover launch through the last wait, excluding ranking, output and process teardown.

The spread runs from the first worker to finish to the last. Mean wait is the average time from a worker’s finish to its last peer’s finish in that phase. It includes scheduling delays. The measure describes imbalance. Actual speedups require separate timing. Opens include reopening a file to share row groups. Claimed bytes include unused partition tails.

| Input | Producers | Until first ready, ms | Through scan, ms | Finish spread, ms | Mean wait, ms | Opens per worker | To reducer or parent, ms | Reducers | Claimed MiB | Reduction, ms | Mean reducer wait, ms | Final wait, ms | Whole interval, ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| phrases100 | 8 | 0.14 | 238.78 | 9.47 | 5.72 | 8–18.5 | 0.03 | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 238.80 |
| top100 | 8 | 0.15 | 237.70 | 10.65 | 5.21 | 7–18.5 | 0.04 | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 237.74 |
| report-Q9-100 | 8 | 0.03 | 122.54 | 2.53 | 1.34 | 11–14 | 0.09 | 8 | 338.62 | 57.93 | 2.11 | 0.03 | 180.47 |
| report-Q11-100 | 8 | 0.16 | 53.56 | 0.89 | 0.48 | 10–15.5 | 0.08 | 8 | 22.87 | 2.23 | 0.11 | 0.03 | 55.91 |
| report-Q14-100 | 8 | 0.13 | 323.75 | 12.58 | 6.60 | 9–16 | 0.09 | 8 | 168.06 | 46.14 | 1.40 | 0.04 | 377.79 |
| report-Q15-100 | 8 | 0.17 | 440.95 | 12.08 | 6.73 | 8.5–16.5 | 0.04 | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 440.99 |
| users100 | 8 | 0.04 | 55.81 | 1.05 | 0.51 | 9.5–16 | 0.08 | 8 | 193.80 | 39.25 | 1.45 | 0.03 | 96.80 |
| pairs-taxi | 8 | 0.03 | 117.81 | 4.65 | 2.30 | 1–2 | 0.09 | 8 | 498.59 | 33.31 | 1.65 | 0.03 | 150.58 |
| pairs-quantity | 8 | 0.04 | 723.77 | 7.53 | 3.39 | 1–2 | 0.19 | 8 | 512.00 | 260.76 | 8.72 | 0.05 | 1008.45 |
| pairs-refresh | 8 | 0.04 | 21.92 | 5.61 | 3.16 | 1–1 | 0.08 | 8 | 57.75 | 4.96 | 0.20 | 0.02 | 27.44 |
| report-Q9-8 | 8 | 0.04 | 16.18 | 3.26 | 2.06 | 1–1 | 0.08 | 8 | 21.48 | 1.89 | 0.08 | 0.03 | 18.16 |
| report-Q14-8 | 8 | 0.15 | 34.02 | 12.55 | 7.13 | 1–1 | 0.10 | 8 | 15.19 | 3.28 | 0.15 | 0.03 | 37.88 |
| report-Q15-8 | 8 | 0.18 | 58.53 | 13.43 | 7.12 | 1–1 | 0.04 | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 58.59 |
| original37 | 8 | 0.04 | 22.97 | 20.19 | 13.26 | 1–23 | 0.03 | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 23.01 |
| original38 | 8 | 0.05 | 14.76 | 9.15 | 6.04 | 1–27 | 0.03 | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 14.79 |

[Events](phases48.csv) · [Checksums](phases48.err) · [Timing hooks](../../../tests/check_worker_phases.py)
