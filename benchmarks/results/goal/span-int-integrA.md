### span-int versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 440.12 | 564.84 | 299.81 | 1.69× | 2.23× | 7/10 | 8/10 |
| pairs-refresh | 30.45 | 36.80 | 26.50 | 1.07× | 1.43× | 9/10 | 9/10 |
| pairs-shuffled | 29.60 | 39.15 | 28.17 | 1.03× | 1.53× | 5/10 | 9/10 |
| pairs-runs | 9.38 | 21.23 | 9.00 | 1.02× | 2.41× | 5/10 | 10/10 |
| pairs-taxi | 315.56 | 161.53 | 262.87 | 1.03× | 0.56× | 6/10 | 2/10 |
| pairs-counter | 18.87 | 34.09 | 16.54 | 1.15× | 2.13× | 8/10 | 10/10 |
| pairs-engine | 28.33 | 46.61 | 25.03 | 1.12× | 1.82× | 7/10 | 10/10 |
| pairs-regions | 33.33 | 31.51 | 31.45 | 0.95× | 0.87× | 4/10 | 4/10 |
| report-Q9-8 | 26.27 | 37.12 | 25.31 | 1.03× | 1.44× | 6/10 | 10/10 |
| report-Q11-8 | 9.16 | 13.94 | 8.54 | 1.07× | 1.60× | 8/10 | 10/10 |
| report-Q14-8 | 76.61 | 100.67 | 55.53 | 1.21× | 1.70× | 7/10 | 8/10 |
| distinct-wide | 16.81 | 23.54 | 15.53 | 1.05× | 1.64× | 5/10 | 10/10 |
| distinct-one | 28.41 | 34.34 | 25.74 | 1.16× | 1.29× | 8/10 | 9/10 |

[integr46-a](integr46-a.csv)

