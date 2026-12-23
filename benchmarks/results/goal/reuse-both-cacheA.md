### reuse-both versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 202.97 | 401.95 | 203.53 | 1.00× | 1.94× | 4/6 | 6/6 |
| report-Q11-100 | 64.52 | 142.60 | 61.81 | 0.97× | 2.18× | 2/6 | 6/6 |
| report-Q14-100 | 396.93 | 880.45 | 392.25 | 1.02× | 2.07× | 5/6 | 6/6 |
| report-Q9-8 | 25.92 | 33.12 | 24.90 | 1.03× | 1.31× | 6/6 | 6/6 |
| report-Q11-8 | 11.05 | 15.69 | 11.21 | 1.02× | 1.24× | 3/6 | 5/6 |
| report-Q14-8 | 52.13 | 93.50 | 60.36 | 0.91× | 1.66× | 1/6 | 6/6 |
| pairs-runs | 10.42 | 24.76 | 10.36 | 1.08× | 2.24× | 3/6 | 6/6 |
| pairs-shuffled | 23.94 | 32.02 | 22.67 | 1.05× | 1.41× | 5/6 | 6/6 |
| pairs-taxi | 173.62 | 102.62 | 86.81 | 2.06× | 1.20× | 6/6 | 6/6 |
| pairs-quantity | 769.97 | 621.72 | 608.05 | 1.23× | 0.99× | 6/6 | 3/6 |
| pairs-regions | 22.26 | 18.78 | 19.90 | 1.15× | 0.98× | 6/6 | 2/6 |
| pairs-engine | 21.29 | 39.01 | 21.60 | 1.03× | 2.01× | 4/6 | 6/6 |
| pairs-counter | 16.18 | 33.37 | 16.71 | 0.97× | 2.10× | 2/6 | 6/6 |
| pairs-refresh | 27.00 | 35.24 | 21.63 | 1.27× | 1.56× | 6/6 | 6/6 |
| distinct-wide | 9.17 | 17.35 | 10.62 | 0.91× | 1.60× | 3/6 | 6/6 |
| distinct-sparse | 5.86 | 8.13 | 6.26 | 1.00× | 1.30× | 3/6 | 6/6 |
| distinct-hot | 9.11 | 18.33 | 9.24 | 0.98× | 1.99× | 2/6 | 5/6 |
| users8 | 9.43 | 23.48 | 9.27 | 1.02× | 2.48× | 3/6 | 6/6 |
| distinct-one | 24.24 | 32.49 | 23.58 | 1.00× | 1.24× | 3/6 | 6/6 |
| report-Q15-8 | 51.34 | 58.45 | 50.78 | 1.01× | 1.14× | 3/6 | 6/6 |

[cache47-a](cache47-a.csv)

