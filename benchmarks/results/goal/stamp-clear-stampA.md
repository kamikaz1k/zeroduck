### stamp-clear versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 264.78 | 503.28 | 233.83 | 1.18× | 2.05× | 17/20 | 17/20 |
| report-Q11-100 | 51.25 | 116.74 | 53.74 | 0.97× | 2.24× | 10/20 | 20/20 |
| report-Q14-100 | 406.80 | 1035.10 | 422.37 | 0.97× | 2.42× | 8/20 | 20/20 |
| report-Q9-8 | 39.34 | 45.38 | 34.46 | 0.91× | 1.31× | 7/20 | 18/20 |
| report-Q11-8 | 9.89 | 13.18 | 9.51 | 0.99× | 1.40× | 9/20 | 19/20 |
| report-Q14-8 | 47.20 | 82.00 | 48.13 | 1.00× | 1.65× | 10/20 | 20/20 |
| pairs-runs | 8.05 | 17.72 | 7.87 | 1.02× | 2.26× | 13/20 | 20/20 |
| pairs-shuffled | 25.51 | 36.25 | 22.98 | 1.09× | 1.51× | 14/20 | 18/20 |
| pairs-taxi | 182.13 | 100.09 | 166.20 | 1.05× | 0.58× | 13/20 | 1/20 |
| pairs-quantity | 659.84 | 543.33 | 588.86 | 0.96× | 0.91× | 8/20 | 6/20 |
| pairs-regions | 22.60 | 20.83 | 21.80 | 1.06× | 0.90× | 14/20 | 4/20 |
| pairs-engine | 20.42 | 36.31 | 19.29 | 1.05× | 1.81× | 16/20 | 19/20 |
| pairs-counter | 15.86 | 32.13 | 15.35 | 1.04× | 2.08× | 15/20 | 20/20 |
| pairs-refresh | 25.20 | 38.64 | 27.24 | 1.00× | 1.43× | 9/20 | 18/20 |
| distinct-wide | 10.26 | 16.59 | 9.34 | 1.07× | 1.86× | 13/20 | 20/20 |
| distinct-sparse | 5.96 | 6.58 | 6.18 | 1.03× | 1.13× | 13/20 | 17/20 |
| distinct-hot | 9.23 | 18.09 | 8.61 | 1.04× | 2.03× | 15/20 | 20/20 |
| users8 | 10.06 | 24.57 | 9.58 | 1.01× | 2.53× | 10/20 | 20/20 |
| distinct-one | 22.84 | 28.48 | 24.49 | 0.98× | 1.19× | 8/20 | 18/20 |
| report-Q15-8 | 48.40 | 58.32 | 49.22 | 1.00× | 1.19× | 10/20 | 17/20 |

[stamp48-a](stamp48-a.csv)

