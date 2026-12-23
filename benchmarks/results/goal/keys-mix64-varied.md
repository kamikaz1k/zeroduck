### keys-mix64 versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| mix-dense | 10.34 | 6.20 | 11.07 | 0.98× | 0.54× | 3/10 | 0/10 |
| mix-low | 15.39 | 11.24 | 16.03 | 0.95× | 0.71× | 4/10 | 1/10 |
| mix-high | 16.06 | 12.14 | 15.99 | 1.04× | 0.79× | 8/10 | 1/10 |
| mix-both | 14.61 | 10.12 | 14.98 | 0.97× | 0.66× | 2/10 | 0/10 |
| mix-long | 15.39 | 15.41 | 15.51 | 0.98× | 0.89× | 4/10 | 2/10 |
| composite-hot | 5.51 | 7.01 | 5.57 | 0.97× | 1.25× | 4/10 | 10/10 |
| composite-wide | 28.08 | 17.82 | 24.62 | 1.13× | 0.73× | 10/10 | 0/10 |
| composite-one | 20.26 | 17.43 | 21.42 | 0.98× | 0.83× | 1/10 | 1/10 |
| composite-sparse | 5.78 | 5.77 | 5.66 | 1.02× | 1.02× | 6/10 | 6/10 |
| report-Q15-8 | 57.69 | 68.32 | 55.74 | 1.02× | 1.22× | 5/10 | 9/10 |
| report-Q15-100 | 446.56 | 682.53 | 424.61 | 1.03× | 1.62× | 8/10 | 10/10 |

[mixed46c](mixed46c.csv)

