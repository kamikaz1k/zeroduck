### span-adaptive versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| distinct-one | 23.55 | 28.86 | 24.26 | 0.97× | 1.23× | 4/12 | 11/12 |
| distinct-wide | 10.29 | 17.56 | 10.72 | 0.81× | 1.53× | 3/12 | 11/12 |
| distinct-sparse | 6.04 | 6.89 | 6.07 | 1.02× | 1.08× | 6/12 | 11/12 |
| distinct-hot | 9.32 | 17.15 | 9.42 | 1.01× | 1.85× | 7/12 | 12/12 |
| pairs-counter | 16.69 | 35.40 | 16.79 | 0.97× | 1.98× | 5/12 | 12/12 |
| pairs-taxi | 183.71 | 104.97 | 90.62 | 1.98× | 1.24× | 11/12 | 9/12 |
| pairs-regions | 21.41 | 17.24 | 18.29 | 1.16× | 0.94× | 12/12 | 1/12 |
| pairs-engine | 20.16 | 36.39 | 19.44 | 1.03× | 1.83× | 8/12 | 12/12 |
| pairs-quantity | 604.28 | 637.66 | 680.56 | 0.91× | 1.03× | 3/12 | 7/12 |
| pairs-refresh | 26.84 | 38.57 | 20.81 | 1.26× | 1.82× | 12/12 | 12/12 |
| pairs-runs | 7.56 | 16.43 | 7.48 | 1.01× | 2.20× | 7/12 | 12/12 |
| pairs-shuffled | 21.27 | 28.72 | 21.00 | 1.00× | 1.33× | 6/12 | 12/12 |
| report-Q14-8 | 49.29 | 75.46 | 49.40 | 0.99× | 1.54× | 4/12 | 12/12 |
| report-Q11-8 | 9.76 | 13.54 | 10.17 | 0.96× | 1.34× | 4/12 | 11/12 |
| report-Q9-8 | 25.95 | 31.89 | 26.02 | 0.98× | 1.21× | 5/12 | 11/12 |
| report-Q9-100 | 228.51 | 450.77 | 239.27 | 0.94× | 1.89× | 3/12 | 12/12 |

[stream46-b](stream46-b.csv)

