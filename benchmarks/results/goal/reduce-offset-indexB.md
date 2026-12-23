### reduce-offset versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-8 | 56.45 | 65.71 | 55.76 | 0.99× | 1.14× | 5/12 | 10/12 |
| distinct-one | 28.56 | 34.66 | 27.10 | 1.02× | 1.32× | 6/12 | 11/12 |
| users8 | 9.88 | 24.50 | 10.43 | 1.00× | 2.49× | 4/12 | 12/12 |
| distinct-hot | 11.33 | 20.31 | 9.49 | 1.08× | 2.12× | 9/12 | 11/12 |
| distinct-sparse | 7.27 | 7.51 | 7.11 | 1.07× | 1.10× | 9/12 | 9/12 |
| distinct-wide | 11.17 | 21.32 | 13.20 | 0.82× | 1.64× | 5/12 | 12/12 |
| pairs-refresh | 32.65 | 39.49 | 31.71 | 1.02× | 1.28× | 7/12 | 11/12 |
| pairs-counter | 23.92 | 45.74 | 26.59 | 0.97× | 1.93× | 5/12 | 11/12 |
| pairs-engine | 27.11 | 42.01 | 23.51 | 1.09× | 1.71× | 8/12 | 12/12 |
| pairs-regions | 27.31 | 23.83 | 28.57 | 0.98× | 0.90× | 5/12 | 2/12 |
| pairs-quantity | 709.99 | 738.54 | 744.99 | 0.93× | 0.86× | 4/12 | 3/12 |
| pairs-taxi | 195.21 | 111.31 | 183.44 | 1.04× | 0.62× | 9/12 | 1/12 |
| pairs-shuffled | 22.82 | 29.92 | 21.44 | 1.09× | 1.43× | 10/12 | 12/12 |
| pairs-runs | 8.20 | 18.04 | 8.27 | 1.02× | 2.37× | 8/12 | 12/12 |
| report-Q14-8 | 46.69 | 84.82 | 47.49 | 0.99× | 1.73× | 6/12 | 12/12 |
| report-Q11-8 | 10.48 | 13.74 | 10.09 | 1.01× | 1.36× | 7/12 | 12/12 |
| report-Q9-8 | 29.50 | 40.86 | 29.25 | 1.06× | 1.26× | 8/12 | 9/12 |
| report-Q14-100 | 496.21 | 1253.41 | 493.29 | 0.98× | 2.35× | 6/12 | 12/12 |
| report-Q11-100 | 54.22 | 150.40 | 53.27 | 1.03× | 2.58× | 8/12 | 12/12 |
| report-Q9-100 | 284.38 | 595.53 | 278.70 | 1.04× | 1.88× | 7/12 | 12/12 |

[index48-b](index48-b.csv)

