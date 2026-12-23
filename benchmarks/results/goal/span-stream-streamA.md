### span-stream versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 222.40 | 504.06 | 241.24 | 0.97× | 2.00× | 5/12 | 12/12 |
| report-Q9-8 | 25.02 | 34.38 | 25.16 | 0.96× | 1.35× | 4/12 | 12/12 |
| report-Q11-8 | 10.23 | 14.86 | 9.84 | 1.04× | 1.51× | 10/12 | 12/12 |
| report-Q14-8 | 54.87 | 85.61 | 51.17 | 1.08× | 1.62× | 8/12 | 11/12 |
| pairs-shuffled | 22.60 | 31.84 | 22.77 | 1.02× | 1.42× | 7/12 | 10/12 |
| pairs-runs | 7.87 | 16.78 | 7.83 | 1.02× | 2.15× | 7/12 | 12/12 |
| pairs-refresh | 27.83 | 40.21 | 29.71 | 0.99× | 1.44× | 6/12 | 12/12 |
| pairs-quantity | 680.26 | 619.90 | 713.75 | 1.01× | 1.00× | 7/12 | 6/12 |
| pairs-engine | 26.76 | 45.09 | 28.47 | 1.00× | 1.65× | 6/12 | 11/12 |
| pairs-regions | 23.01 | 18.40 | 25.32 | 0.93× | 0.77× | 4/12 | 0/12 |
| pairs-taxi | 183.39 | 115.78 | 200.89 | 0.96× | 0.52× | 4/12 | 0/12 |
| pairs-counter | 15.53 | 31.83 | 15.48 | 1.01× | 2.09× | 6/12 | 12/12 |
| distinct-hot | 9.81 | 18.69 | 9.66 | 1.01× | 1.93× | 7/12 | 12/12 |
| distinct-sparse | 5.72 | 6.45 | 5.77 | 0.98× | 1.11× | 6/12 | 10/12 |
| distinct-wide | 10.29 | 18.10 | 10.74 | 1.04× | 1.90× | 7/12 | 11/12 |
| distinct-one | 23.99 | 29.16 | 23.83 | 0.98× | 1.23× | 5/12 | 11/12 |

[stream46-a](stream46-a.csv)

