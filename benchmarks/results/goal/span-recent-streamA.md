### span-recent versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 222.40 | 504.06 | 238.62 | 0.96× | 2.03× | 5/12 | 12/12 |
| report-Q9-8 | 25.02 | 34.38 | 25.48 | 0.97× | 1.34× | 4/12 | 12/12 |
| report-Q11-8 | 10.23 | 14.86 | 10.00 | 1.06× | 1.45× | 8/12 | 12/12 |
| report-Q14-8 | 54.87 | 85.61 | 49.85 | 1.03× | 1.68× | 7/12 | 11/12 |
| pairs-shuffled | 22.60 | 31.84 | 21.11 | 1.09× | 1.55× | 11/12 | 12/12 |
| pairs-runs | 7.87 | 16.78 | 7.73 | 1.03× | 2.21× | 7/12 | 12/12 |
| pairs-refresh | 27.83 | 40.21 | 22.79 | 1.22× | 1.80× | 11/12 | 11/12 |
| pairs-quantity | 680.26 | 619.90 | 777.69 | 0.95× | 0.92× | 3/12 | 4/12 |
| pairs-engine | 26.76 | 45.09 | 27.10 | 1.08× | 1.95× | 7/12 | 11/12 |
| pairs-regions | 23.01 | 18.40 | 19.73 | 1.18× | 0.91× | 9/12 | 4/12 |
| pairs-taxi | 183.39 | 115.78 | 81.19 | 2.11× | 1.36× | 12/12 | 12/12 |
| pairs-counter | 15.53 | 31.83 | 16.24 | 0.98× | 1.94× | 2/12 | 12/12 |
| distinct-hot | 9.81 | 18.69 | 9.81 | 0.97× | 1.85× | 5/12 | 12/12 |
| distinct-sparse | 5.72 | 6.45 | 5.84 | 1.00× | 1.10× | 6/12 | 11/12 |
| distinct-wide | 10.29 | 18.10 | 10.91 | 1.06× | 1.79× | 8/12 | 12/12 |
| distinct-one | 23.99 | 29.16 | 25.73 | 0.93× | 1.14× | 4/12 | 8/12 |

[stream46-a](stream46-a.csv)

