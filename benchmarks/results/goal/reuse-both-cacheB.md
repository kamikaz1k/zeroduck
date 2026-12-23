### reuse-both versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-8 | 52.99 | 61.07 | 51.61 | 1.03× | 1.16× | 5/6 | 6/6 |
| distinct-one | 28.20 | 36.88 | 28.34 | 0.98× | 1.36× | 3/6 | 6/6 |
| users8 | 9.66 | 22.78 | 9.99 | 0.99× | 2.32× | 3/6 | 6/6 |
| distinct-hot | 9.05 | 17.87 | 9.01 | 0.97× | 2.00× | 2/6 | 6/6 |
| distinct-sparse | 5.92 | 6.86 | 6.45 | 0.95× | 1.07× | 1/6 | 5/6 |
| distinct-wide | 9.11 | 17.91 | 12.21 | 0.77× | 1.53× | 2/6 | 6/6 |
| pairs-refresh | 24.50 | 35.41 | 19.42 | 1.28× | 1.73× | 6/6 | 6/6 |
| pairs-counter | 19.03 | 36.26 | 17.53 | 1.09× | 2.00× | 5/6 | 6/6 |
| pairs-engine | 19.60 | 34.76 | 18.60 | 1.05× | 1.87× | 5/6 | 6/6 |
| pairs-regions | 23.02 | 19.78 | 19.49 | 1.14× | 0.97× | 4/6 | 3/6 |
| pairs-quantity | 577.93 | 509.98 | 624.71 | 0.94× | 0.82× | 2/6 | 0/6 |
| pairs-taxi | 191.02 | 117.26 | 101.32 | 2.12× | 1.18× | 6/6 | 5/6 |
| pairs-shuffled | 21.62 | 27.70 | 19.28 | 1.15× | 1.45× | 6/6 | 6/6 |
| pairs-runs | 7.81 | 18.57 | 8.02 | 1.08× | 2.17× | 4/6 | 5/6 |
| report-Q14-8 | 47.62 | 74.88 | 47.97 | 0.99× | 1.53× | 2/6 | 6/6 |
| report-Q11-8 | 9.32 | 13.23 | 9.04 | 1.00× | 1.45× | 3/6 | 6/6 |
| report-Q9-8 | 25.54 | 33.19 | 25.18 | 1.01× | 1.30× | 3/6 | 6/6 |
| report-Q14-100 | 430.20 | 1134.34 | 451.20 | 0.93× | 2.56× | 2/6 | 6/6 |
| report-Q11-100 | 65.80 | 156.44 | 88.85 | 0.94× | 2.14× | 3/6 | 6/6 |
| report-Q9-100 | 249.14 | 558.45 | 268.63 | 0.83× | 1.73× | 2/6 | 5/6 |

[cache47-b](cache47-b.csv)

