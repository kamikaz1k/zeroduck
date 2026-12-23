### span-recent versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 220.22 | 428.62 | 227.49 | 0.99× | 1.89× | 7/16 | 16/16 |
| report-Q9-8 | 26.47 | 33.62 | 26.10 | 1.01× | 1.30× | 9/16 | 16/16 |
| report-Q14-8 | 50.73 | 77.18 | 50.58 | 1.02× | 1.55× | 9/16 | 16/16 |
| report-Q11-8 | 10.58 | 13.22 | 10.16 | 1.04× | 1.39× | 9/16 | 15/16 |
| pairs-refresh | 25.45 | 36.07 | 20.01 | 1.29× | 1.66× | 14/16 | 16/16 |
| pairs-taxi | 167.22 | 97.42 | 82.03 | 2.07× | 1.18× | 16/16 | 14/16 |
| pairs-engine | 20.03 | 36.97 | 19.66 | 1.05× | 1.84× | 13/16 | 16/16 |
| pairs-runs | 7.55 | 16.48 | 7.68 | 1.01× | 2.14× | 8/16 | 16/16 |
| pairs-shuffled | 23.05 | 29.66 | 21.74 | 1.03× | 1.43× | 11/16 | 15/16 |
| pairs-regions | 27.29 | 24.68 | 29.46 | 1.20× | 0.93× | 13/16 | 7/16 |
| pairs-counter | 16.45 | 35.29 | 17.58 | 0.96× | 1.97× | 4/16 | 16/16 |
| pairs-quantity | 638.99 | 540.69 | 608.96 | 1.03× | 0.92× | 9/16 | 5/16 |
| distinct-hot | 9.54 | 19.19 | 9.88 | 1.00× | 1.93× | 8/16 | 16/16 |
| distinct-sparse | 5.78 | 6.23 | 5.96 | 0.99× | 1.09× | 7/16 | 12/16 |
| distinct-wide | 10.54 | 19.92 | 12.03 | 0.95× | 1.77× | 7/16 | 15/16 |
| distinct-one | 25.09 | 30.77 | 25.54 | 0.96× | 1.16× | 5/16 | 15/16 |

[block46-a](block46-a.csv) · [block46-b](block46-b.csv)

