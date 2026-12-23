### group-direct versus v44 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v44 | DuckDB | Candidate | vs v44 | vs DuckDB | Wins vs v44 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| self-spread-group | 14.49 | 21.73 | 15.07 | 0.96× | 1.43× | 1/8 | 8/8 |
| self-many-group | 54.48 | 46.37 | 60.21 | 0.92× | 0.86× | 3/8 | 2/8 |
| self-dict-group | 3.88 | 6.50 | 4.24 | 1.01× | 1.53× | 5/8 | 8/8 |
| self-hot-group | 13.16 | 19.56 | 13.73 | 0.96× | 1.41× | 3/8 | 8/8 |
| exact-Title-8 | 131.46 | 170.09 | 132.45 | 0.99× | 1.33× | 3/8 | 8/8 |
| exact-URL-8 | 150.31 | 159.05 | 176.75 | 0.94× | 0.85× | 3/8 | 3/8 |
| distinct-wide | 19.04 | 22.70 | 16.08 | 1.27× | 1.49× | 6/8 | 6/8 |
| distinct-hot | 10.52 | 19.28 | 10.09 | 1.03× | 1.89× | 6/8 | 7/8 |
| distinct-sparse | 10.66 | 9.46 | 11.66 | 1.05× | 0.89× | 4/8 | 2/8 |
| distinct-one | 26.86 | 27.35 | 23.77 | 1.10× | 1.20× | 8/8 | 8/8 |
| pairs-shuffled | 25.49 | 33.49 | 25.89 | 1.01× | 1.39× | 4/8 | 7/8 |
| pairs-runs | 7.86 | 18.42 | 7.97 | 0.99× | 2.26× | 4/8 | 8/8 |
| composite-sparse | 6.51 | 6.04 | 6.33 | 0.99× | 0.96× | 4/8 | 0/8 |
| composite-wide | 33.09 | 18.25 | 33.32 | 1.01× | 0.58× | 4/8 | 0/8 |
| composite-one | 22.97 | 17.45 | 20.09 | 1.15× | 0.86× | 8/8 | 0/8 |
| composite-hot | 5.73 | 7.23 | 5.59 | 1.04× | 1.32× | 5/8 | 8/8 |
| report-Q15-8 | 64.03 | 59.23 | 56.11 | 1.17× | 1.10× | 7/8 | 7/8 |
| report-Q14-8 | 62.67 | 76.38 | 51.02 | 1.22× | 1.47× | 8/8 | 8/8 |
| report-Q11-8 | 15.49 | 19.89 | 13.65 | 1.15× | 1.46× | 6/8 | 7/8 |
| report-Q9-8 | 29.81 | 32.39 | 28.29 | 1.06× | 1.13× | 8/8 | 8/8 |
| Q13 phrase ranking | 329.48 | 631.19 | 320.09 | 1.05× | 1.87× | 5/8 | 8/8 |
| Q6 distinct phrases | 300.79 | 457.72 | 268.28 | 1.08× | 1.64× | 6/8 | 7/8 |
| report-Q15-100 | 645.40 | 717.34 | 487.73 | 1.36× | 1.44× | 7/8 | 7/8 |
| report-Q14-100 | 629.63 | 1034.19 | 445.89 | 1.25× | 2.13× | 5/8 | 7/8 |
| report-Q11-100 | 87.26 | 122.37 | 64.55 | 1.37× | 1.83× | 7/8 | 7/8 |
| report-Q9-100 | 290.00 | 467.41 | 288.00 | 1.00× | 1.64× | 4/8 | 8/8 |

[queue-candidates-rev](queue-candidates-rev.csv)

