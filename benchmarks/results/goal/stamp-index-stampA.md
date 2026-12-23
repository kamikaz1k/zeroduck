### stamp-index versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 264.78 | 503.28 | 241.64 | 1.24× | 2.18× | 14/20 | 20/20 |
| report-Q11-100 | 51.25 | 116.74 | 49.00 | 1.01× | 2.38× | 11/20 | 20/20 |
| report-Q14-100 | 406.80 | 1035.10 | 409.60 | 0.97× | 2.40× | 7/20 | 19/20 |
| report-Q9-8 | 39.34 | 45.38 | 35.20 | 1.01× | 1.42× | 10/20 | 18/20 |
| report-Q11-8 | 9.89 | 13.18 | 9.16 | 1.07× | 1.51× | 15/20 | 20/20 |
| report-Q14-8 | 47.20 | 82.00 | 47.07 | 0.99× | 1.62× | 9/20 | 20/20 |
| pairs-runs | 8.05 | 17.72 | 7.76 | 1.03× | 2.28× | 15/20 | 20/20 |
| pairs-shuffled | 25.51 | 36.25 | 23.76 | 1.05× | 1.47× | 13/20 | 18/20 |
| pairs-taxi | 182.13 | 100.09 | 166.14 | 1.09× | 0.59× | 16/20 | 2/20 |
| pairs-quantity | 659.84 | 543.33 | 602.02 | 1.03× | 0.94× | 11/20 | 5/20 |
| pairs-regions | 22.60 | 20.83 | 21.81 | 1.05× | 0.92× | 14/20 | 8/20 |
| pairs-engine | 20.42 | 36.31 | 19.18 | 1.05× | 1.85× | 16/20 | 19/20 |
| pairs-counter | 15.86 | 32.13 | 15.62 | 1.01× | 2.08× | 11/20 | 20/20 |
| pairs-refresh | 25.20 | 38.64 | 26.75 | 1.03× | 1.51× | 12/20 | 17/20 |
| distinct-wide | 10.26 | 16.59 | 9.98 | 1.00× | 1.82× | 10/20 | 20/20 |
| distinct-sparse | 5.96 | 6.58 | 6.22 | 1.01× | 1.13× | 10/20 | 16/20 |
| distinct-hot | 9.23 | 18.09 | 8.84 | 1.03× | 2.02× | 13/20 | 20/20 |
| users8 | 10.06 | 24.57 | 9.63 | 1.01× | 2.58× | 12/20 | 20/20 |
| distinct-one | 22.84 | 28.48 | 23.09 | 1.02× | 1.25× | 12/20 | 20/20 |
| report-Q15-8 | 48.40 | 58.32 | 48.04 | 1.00× | 1.20× | 10/20 | 20/20 |

[stamp48-a](stamp48-a.csv)

