### active-cache versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 225.70 | 454.26 | 219.11 | 1.02× | 2.05× | 14/20 | 20/20 |
| report-Q11-100 | 52.12 | 116.71 | 51.92 | 1.00× | 2.28× | 10/20 | 20/20 |
| report-Q14-100 | 423.73 | 893.90 | 408.87 | 1.05× | 2.25× | 11/20 | 20/20 |
| report-Q9-8 | 26.26 | 34.22 | 26.65 | 1.00× | 1.26× | 10/20 | 20/20 |
| report-Q11-8 | 8.99 | 13.62 | 9.28 | 0.99× | 1.41× | 7/20 | 20/20 |
| report-Q14-8 | 45.55 | 75.87 | 46.63 | 0.99× | 1.65× | 7/20 | 19/20 |
| pairs-runs | 7.46 | 15.75 | 7.45 | 1.00× | 2.13× | 10/20 | 20/20 |
| pairs-shuffled | 21.40 | 28.22 | 19.20 | 1.12× | 1.48× | 16/20 | 20/20 |
| pairs-taxi | 171.20 | 97.69 | 86.46 | 2.01× | 1.16× | 20/20 | 19/20 |
| pairs-quantity | 672.60 | 642.92 | 682.97 | 0.93× | 0.90× | 7/20 | 5/20 |
| pairs-regions | 26.20 | 19.14 | 20.62 | 1.18× | 0.94× | 16/20 | 4/20 |
| pairs-engine | 24.06 | 47.24 | 24.57 | 0.90× | 1.82× | 8/20 | 20/20 |
| pairs-counter | 16.33 | 33.44 | 16.64 | 1.00× | 2.01× | 10/20 | 20/20 |
| pairs-refresh | 30.24 | 44.73 | 24.30 | 1.32× | 1.86× | 18/20 | 19/20 |
| distinct-wide | 12.82 | 19.42 | 11.88 | 1.07× | 1.97× | 12/20 | 19/20 |
| distinct-sparse | 6.49 | 7.40 | 6.82 | 1.02× | 1.09× | 10/20 | 15/20 |
| distinct-hot | 10.26 | 20.19 | 9.81 | 1.03× | 2.07× | 17/20 | 20/20 |
| users8 | 10.09 | 25.79 | 9.88 | 1.02× | 2.58× | 11/20 | 20/20 |
| distinct-one | 24.48 | 30.67 | 23.49 | 1.03× | 1.23× | 13/20 | 19/20 |
| report-Q15-8 | 50.63 | 67.77 | 50.10 | 0.98× | 1.26× | 8/20 | 18/20 |
| degree-single | 18.67 | 19.22 | 17.87 | 1.06× | 1.07× | 15/20 | 13/20 |
| degree-common | 12.59 | 17.32 | 12.38 | 1.07× | 1.39× | 12/20 | 20/20 |
| degree-unique | 22.95 | 27.17 | 23.92 | 0.94× | 1.14× | 5/20 | 20/20 |

[window48-a](window48-a.csv)

