### parts-512 versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 226.55 | 463.67 | 241.95 | 0.93× | 1.94× | 4/20 | 19/20 |
| report-Q11-100 | 59.33 | 130.05 | 60.77 | 0.97× | 2.17× | 7/20 | 20/20 |
| report-Q14-100 | 492.94 | 954.98 | 495.21 | 1.02× | 2.09× | 12/20 | 18/20 |
| report-Q9-8 | 26.24 | 34.58 | 29.20 | 0.93× | 1.13× | 2/20 | 17/20 |
| report-Q11-8 | 10.30 | 14.32 | 12.51 | 0.82× | 1.11× | 5/20 | 18/20 |
| report-Q14-8 | 49.15 | 78.85 | 49.72 | 1.00× | 1.51× | 10/20 | 20/20 |
| pairs-runs | 7.70 | 16.56 | 10.65 | 0.72× | 1.53× | 0/20 | 19/20 |
| pairs-shuffled | 24.47 | 36.76 | 36.76 | 0.71× | 1.01× | 4/20 | 11/20 |
| pairs-taxi | 171.56 | 100.93 | 161.43 | 1.04× | 0.61× | 14/20 | 1/20 |
| pairs-quantity | 599.70 | 614.92 | 741.20 | 0.86× | 0.85× | 5/20 | 6/20 |
| pairs-regions | 25.35 | 25.40 | 30.24 | 0.88× | 0.77× | 4/20 | 3/20 |
| pairs-engine | 21.98 | 39.07 | 25.70 | 0.86× | 1.51× | 1/20 | 19/20 |
| pairs-counter | 21.17 | 38.17 | 20.63 | 0.94× | 1.77× | 8/20 | 19/20 |
| pairs-refresh | 25.44 | 35.76 | 30.34 | 0.92× | 1.24× | 5/20 | 16/20 |
| distinct-wide | 11.32 | 19.84 | 16.34 | 0.66× | 1.31× | 4/20 | 16/20 |
| distinct-sparse | 5.82 | 6.77 | 8.50 | 0.71× | 0.80× | 3/20 | 1/20 |
| distinct-hot | 9.58 | 18.39 | 13.27 | 0.71× | 1.46× | 0/20 | 20/20 |
| users8 | 9.34 | 24.33 | 9.53 | 0.99× | 2.53× | 9/20 | 20/20 |

[parts47-a](parts47-a.csv) · [parts47-b](parts47-b.csv)

