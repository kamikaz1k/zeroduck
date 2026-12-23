### group-queue versus v44 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v44 | DuckDB | Candidate | vs v44 | vs DuckDB | Wins vs v44 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| self-spread-group | 14.49 | 21.73 | 14.67 | 0.97× | 1.48× | 3/8 | 8/8 |
| self-many-group | 54.48 | 46.37 | 54.65 | 1.04× | 0.88× | 5/8 | 1/8 |
| self-dict-group | 3.88 | 6.50 | 3.96 | 1.01× | 1.64× | 4/8 | 8/8 |
| self-hot-group | 13.16 | 19.56 | 13.58 | 0.97× | 1.42× | 1/8 | 8/8 |
| exact-Title-8 | 131.46 | 170.09 | 136.04 | 0.98× | 1.28× | 4/8 | 7/8 |
| exact-URL-8 | 150.31 | 159.05 | 151.74 | 0.91× | 1.03× | 3/8 | 6/8 |
| distinct-wide | 19.04 | 22.70 | 18.50 | 1.30× | 1.53× | 7/8 | 7/8 |
| distinct-hot | 10.52 | 19.28 | 10.30 | 1.01× | 1.90× | 5/8 | 8/8 |
| distinct-sparse | 10.66 | 9.46 | 11.37 | 1.09× | 0.86× | 5/8 | 3/8 |
| distinct-one | 26.86 | 27.35 | 24.27 | 1.09× | 1.20× | 7/8 | 7/8 |
| pairs-shuffled | 25.49 | 33.49 | 25.61 | 0.98× | 1.34× | 3/8 | 7/8 |
| pairs-runs | 7.86 | 18.42 | 8.26 | 0.92× | 2.20× | 3/8 | 8/8 |
| composite-sparse | 6.51 | 6.04 | 6.44 | 1.00× | 0.97× | 4/8 | 3/8 |
| composite-wide | 33.09 | 18.25 | 32.82 | 1.03× | 0.59× | 5/8 | 0/8 |
| composite-one | 22.97 | 17.45 | 20.06 | 1.15× | 0.87× | 7/8 | 0/8 |
| composite-hot | 5.73 | 7.23 | 5.77 | 1.02× | 1.23× | 5/8 | 8/8 |
| report-Q15-8 | 64.03 | 59.23 | 58.81 | 1.14× | 1.06× | 6/8 | 6/8 |
| report-Q14-8 | 62.67 | 76.38 | 56.18 | 1.14× | 1.32× | 7/8 | 8/8 |
| report-Q11-8 | 15.49 | 19.89 | 15.50 | 1.15× | 1.32× | 6/8 | 8/8 |
| report-Q9-8 | 29.81 | 32.39 | 28.93 | 1.05× | 1.14× | 8/8 | 8/8 |
| Q13 phrase ranking | 329.48 | 631.19 | 431.62 | 0.80× | 1.53× | 3/8 | 6/8 |
| Q6 distinct phrases | 300.79 | 457.72 | 297.28 | 1.03× | 1.67× | 4/8 | 7/8 |
| report-Q15-100 | 645.40 | 717.34 | 494.91 | 1.41× | 1.36× | 5/8 | 7/8 |
| report-Q14-100 | 629.63 | 1034.19 | 464.31 | 1.22× | 1.97× | 7/8 | 8/8 |
| report-Q11-100 | 87.26 | 122.37 | 68.20 | 1.39× | 1.84× | 7/8 | 8/8 |
| report-Q9-100 | 290.00 | 467.41 | 258.10 | 1.11× | 1.79× | 5/8 | 8/8 |

[queue-candidates-rev](queue-candidates-rev.csv)

