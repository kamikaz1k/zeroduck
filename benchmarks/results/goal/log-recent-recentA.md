### log-recent versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-refresh | 31.03 | 37.69 | 24.48 | 1.29× | 1.52× | 9/9 | 9/9 |
| pairs-engine | 23.71 | 37.12 | 23.07 | 1.03× | 1.62× | 6/9 | 9/9 |
| pairs-shuffled | 23.27 | 31.77 | 22.17 | 1.02× | 1.43× | 6/9 | 9/9 |
| pairs-taxi | 202.27 | 107.49 | 107.41 | 1.91× | 1.11× | 9/9 | 7/9 |
| pairs-regions | 33.01 | 21.30 | 27.36 | 1.24× | 0.82× | 9/9 | 0/9 |
| pairs-runs | 7.79 | 16.86 | 7.71 | 0.98× | 2.16× | 3/9 | 9/9 |
| distinct-wide | 16.04 | 19.12 | 15.82 | 0.98× | 1.25× | 4/9 | 9/9 |
| distinct-one | 27.18 | 29.73 | 26.04 | 0.98× | 1.10× | 4/9 | 7/9 |
| distinct-sparse | 6.96 | 6.76 | 7.14 | 0.99× | 1.02× | 3/9 | 5/9 |
| distinct-hot | 11.00 | 20.89 | 11.06 | 1.00× | 1.89× | 4/9 | 9/9 |
| report-Q9-8 | 29.49 | 32.89 | 29.43 | 0.99× | 1.13× | 3/9 | 9/9 |
| report-Q11-8 | 10.84 | 12.79 | 10.40 | 1.06× | 1.23× | 6/9 | 9/9 |
| report-Q14-8 | 52.55 | 76.25 | 52.78 | 0.99× | 1.44× | 4/9 | 9/9 |
| report-Q9-100 | 265.44 | 428.92 | 266.47 | 1.04× | 1.61× | 5/9 | 9/9 |

[recent46a](recent46a.csv)

