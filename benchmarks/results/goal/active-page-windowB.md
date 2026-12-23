### active-page versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| degree-unique | 23.00 | 32.60 | 24.27 | 1.02× | 1.37× | 10/20 | 20/20 |
| degree-common | 13.30 | 19.11 | 13.60 | 0.97× | 1.40× | 9/20 | 19/20 |
| degree-single | 19.42 | 20.54 | 18.81 | 1.02× | 1.09× | 14/20 | 16/20 |
| report-Q15-8 | 51.96 | 69.05 | 52.43 | 0.99× | 1.29× | 9/20 | 20/20 |
| distinct-one | 23.91 | 32.07 | 24.62 | 0.97× | 1.25× | 9/20 | 19/20 |
| users8 | 11.98 | 35.08 | 10.96 | 0.93× | 2.76× | 8/20 | 20/20 |
| distinct-hot | 10.70 | 24.28 | 12.89 | 0.84× | 1.84× | 7/20 | 18/20 |
| distinct-sparse | 6.80 | 7.19 | 6.48 | 1.00× | 1.11× | 10/20 | 14/20 |
| distinct-wide | 11.85 | 20.07 | 12.31 | 0.85× | 1.72× | 8/20 | 20/20 |
| pairs-refresh | 33.79 | 43.44 | 27.95 | 1.31× | 1.73× | 17/20 | 17/20 |
| pairs-counter | 17.31 | 34.14 | 17.02 | 1.02× | 2.06× | 11/20 | 20/20 |
| pairs-engine | 22.29 | 38.85 | 21.57 | 1.04× | 1.81× | 12/20 | 20/20 |
| pairs-regions | 23.38 | 20.23 | 19.61 | 1.20× | 1.01× | 18/20 | 11/20 |
| pairs-quantity | 727.82 | 726.83 | 825.03 | 0.88× | 0.91× | 9/20 | 8/20 |
| pairs-taxi | 230.57 | 118.86 | 110.56 | 1.93× | 1.05× | 18/20 | 12/20 |
| pairs-shuffled | 23.81 | 31.99 | 22.96 | 1.02× | 1.40× | 12/20 | 18/20 |
| pairs-runs | 8.23 | 18.00 | 8.50 | 0.95× | 2.12× | 6/20 | 20/20 |
| report-Q14-8 | 46.91 | 87.59 | 47.62 | 0.99× | 1.82× | 8/20 | 19/20 |
| report-Q11-8 | 10.10 | 13.99 | 10.00 | 0.99× | 1.38× | 9/20 | 20/20 |
| report-Q9-8 | 28.18 | 36.67 | 27.63 | 1.04× | 1.33× | 14/20 | 20/20 |
| report-Q14-100 | 457.30 | 1167.95 | 505.55 | 0.96× | 2.30× | 9/20 | 20/20 |
| report-Q11-100 | 57.77 | 161.21 | 62.65 | 1.01× | 2.52× | 11/20 | 20/20 |
| report-Q9-100 | 307.24 | 567.90 | 261.89 | 1.09× | 2.10× | 14/20 | 20/20 |

[window48-b](window48-b.csv)

