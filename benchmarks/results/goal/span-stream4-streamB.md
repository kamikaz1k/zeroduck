### span-stream4 versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| distinct-one | 23.55 | 28.86 | 25.00 | 0.98× | 1.17× | 6/12 | 12/12 |
| distinct-wide | 10.29 | 17.56 | 10.33 | 0.94× | 1.81× | 4/12 | 10/12 |
| distinct-sparse | 6.04 | 6.89 | 5.93 | 1.05× | 1.16× | 10/12 | 10/12 |
| distinct-hot | 9.32 | 17.15 | 8.82 | 1.06× | 1.96× | 8/12 | 12/12 |
| pairs-counter | 16.69 | 35.40 | 16.75 | 0.99× | 1.96× | 4/12 | 11/12 |
| pairs-taxi | 183.71 | 104.97 | 168.24 | 1.07× | 0.61× | 7/12 | 0/12 |
| pairs-regions | 21.41 | 17.24 | 21.77 | 0.98× | 0.78× | 5/12 | 0/12 |
| pairs-engine | 20.16 | 36.39 | 19.73 | 1.03× | 1.81× | 8/12 | 12/12 |
| pairs-quantity | 604.28 | 637.66 | 612.94 | 0.99× | 1.07× | 5/12 | 7/12 |
| pairs-refresh | 26.84 | 38.57 | 27.66 | 0.97× | 1.38× | 4/12 | 12/12 |
| pairs-runs | 7.56 | 16.43 | 7.48 | 0.99× | 2.21× | 6/12 | 12/12 |
| pairs-shuffled | 21.27 | 28.72 | 21.17 | 1.00× | 1.34× | 6/12 | 12/12 |
| report-Q14-8 | 49.29 | 75.46 | 49.26 | 1.00× | 1.46× | 6/12 | 11/12 |
| report-Q11-8 | 9.76 | 13.54 | 10.73 | 0.93× | 1.29× | 4/12 | 12/12 |
| report-Q9-8 | 25.95 | 31.89 | 25.78 | 1.01× | 1.21× | 7/12 | 12/12 |
| report-Q9-100 | 228.51 | 450.77 | 232.61 | 0.98× | 1.93× | 6/12 | 12/12 |

[stream46-b](stream46-b.csv)

