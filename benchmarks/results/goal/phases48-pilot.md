## Finishing times of scan and reduction workers

Medians over 1 instrumented calls after one warmup. All outputs agreed with DuckDB and the uninstrumented reader. Each producer records its last file open and its completion in a private slot. A reducer can reuse the same slot after all producers have exited. Times cover launch through the last wait, excluding ranking, output and process teardown.

The spread runs from the first worker to finish to the last. Mean wait is the average time from a worker’s finish to its last peer’s finish in that phase. It includes scheduling delays. The measure describes imbalance. Actual speedups require separate timing. Opens include reopening a file to share row groups. Claimed bytes include unused partition tails.

| Input | Producers | Until first ready, ms | Through scan, ms | Finish spread, ms | Mean wait, ms | Opens per worker | To reducer or parent, ms | Reducers | Claimed MiB | Reduction, ms | Mean reducer wait, ms | Final wait, ms | Whole interval, ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-8 | 8 | 0.06 | 14.31 | 3.30 | 1.57 | 1–1 | 0.08 | 8 | 21.45 | 1.82 | 0.07 | 0.05 | 16.25 |
| report-Q15-8 | 8 | 0.15 | 39.66 | 14.65 | 7.97 | 1–1 | 0.06 | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 39.72 |
| phrases8 | 8 | 0.12 | 26.41 | 12.57 | 7.82 | 1–1 | 0.04 | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 26.45 |
| top8 | 8 | 0.13 | 27.02 | 11.76 | 7.09 | 1–1 | 0.05 | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 27.07 |
| pairs-shuffled | 8 | 0.04 | 12.19 | 1.14 | 0.58 | 1–1 | 0.07 | 8 | 63.87 | 3.48 | 0.12 | 0.04 | 15.77 |
| users8 | 8 | 0.04 | 6.28 | 2.75 | 1.13 | 1–1 | 0.06 | 8 | 10.86 | 1.05 | 0.06 | 0.02 | 7.41 |

[Events](phases48-pilot.csv) · [Checksums](phases48-pilot.err) · [Timing hooks](../../../tests/check_worker_phases.py)
