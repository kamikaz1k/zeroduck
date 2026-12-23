### keys-cache versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| mix-dense | 10.34 | 6.20 | 11.07 | 0.98× | 0.56× | 2/10 | 0/10 |
| mix-low | 15.39 | 11.24 | 16.26 | 0.95× | 0.65× | 3/10 | 1/10 |
| mix-high | 16.06 | 12.14 | 15.72 | 1.02× | 0.80× | 5/10 | 1/10 |
| mix-both | 14.61 | 10.12 | 14.73 | 0.98× | 0.68× | 4/10 | 1/10 |
| mix-long | 15.39 | 15.41 | 15.29 | 1.00× | 0.93× | 5/10 | 5/10 |
| composite-hot | 5.51 | 7.01 | 5.72 | 0.95× | 1.19× | 2/10 | 10/10 |
| composite-wide | 28.08 | 17.82 | 35.07 | 0.82× | 0.50× | 1/10 | 0/10 |
| composite-one | 20.26 | 17.43 | 20.35 | 1.03× | 0.89× | 6/10 | 0/10 |
| composite-sparse | 5.78 | 5.77 | 6.01 | 0.97× | 0.96× | 3/10 | 1/10 |
| report-Q15-8 | 57.69 | 68.32 | 55.61 | 1.03× | 1.21× | 6/10 | 8/10 |
| report-Q15-100 | 446.56 | 682.53 | 451.15 | 0.98× | 1.39× | 5/10 | 10/10 |

[mixed46c](mixed46c.csv)

