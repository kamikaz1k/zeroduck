### log-recent versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 261.32 | 455.15 | 271.58 | 0.96× | 1.65× | 1/9 | 8/9 |
| report-Q14-8 | 53.66 | 76.78 | 53.94 | 1.00× | 1.42× | 4/9 | 9/9 |
| report-Q11-8 | 12.12 | 14.62 | 10.39 | 1.08× | 1.31× | 8/9 | 9/9 |
| report-Q9-8 | 29.04 | 34.13 | 29.34 | 0.97× | 1.10× | 1/9 | 8/9 |
| distinct-hot | 10.38 | 19.42 | 10.32 | 1.06× | 1.89× | 5/9 | 9/9 |
| distinct-sparse | 7.58 | 6.96 | 7.45 | 1.02× | 0.94× | 5/9 | 1/9 |
| distinct-one | 28.53 | 31.11 | 27.43 | 1.10× | 1.11× | 6/9 | 8/9 |
| distinct-wide | 16.16 | 23.28 | 15.95 | 1.05× | 1.48× | 6/9 | 9/9 |
| pairs-runs | 8.48 | 18.00 | 8.48 | 1.04× | 2.27× | 5/9 | 9/9 |
| pairs-regions | 23.80 | 17.47 | 20.78 | 1.14× | 0.84× | 9/9 | 0/9 |
| pairs-taxi | 180.49 | 98.62 | 90.25 | 2.00× | 1.09× | 8/9 | 6/9 |
| pairs-shuffled | 26.75 | 33.50 | 23.77 | 1.06× | 1.50× | 8/9 | 9/9 |
| pairs-engine | 23.64 | 37.51 | 23.13 | 1.03× | 1.58× | 6/9 | 9/9 |
| pairs-refresh | 27.19 | 35.59 | 22.59 | 1.20× | 1.63× | 9/9 | 9/9 |

[recent46b](recent46b.csv)

