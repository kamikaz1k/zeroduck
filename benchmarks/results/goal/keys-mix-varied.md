### keys-mix versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| mix-dense | 10.34 | 6.20 | 11.36 | 0.95× | 0.57× | 4/10 | 0/10 |
| mix-low | 15.39 | 11.24 | 16.36 | 0.94× | 0.65× | 4/10 | 0/10 |
| mix-high | 16.06 | 12.14 | 15.19 | 1.01× | 0.78× | 6/10 | 1/10 |
| mix-both | 14.61 | 10.12 | 14.45 | 1.01× | 0.69× | 6/10 | 0/10 |
| mix-long | 15.39 | 15.41 | 15.69 | 0.99× | 0.87× | 3/10 | 3/10 |
| composite-hot | 5.51 | 7.01 | 5.80 | 0.93× | 1.18× | 1/10 | 10/10 |
| composite-wide | 28.08 | 17.82 | 23.77 | 1.16× | 0.74× | 10/10 | 0/10 |
| composite-one | 20.26 | 17.43 | 20.97 | 0.98× | 0.84× | 4/10 | 1/10 |
| composite-sparse | 5.78 | 5.77 | 5.80 | 0.99× | 0.98× | 5/10 | 3/10 |
| report-Q15-8 | 57.69 | 68.32 | 57.54 | 1.01× | 1.11× | 6/10 | 9/10 |
| report-Q15-100 | 446.56 | 682.53 | 453.41 | 0.99× | 1.43× | 4/10 | 9/10 |

[mixed46c](mixed46c.csv)

