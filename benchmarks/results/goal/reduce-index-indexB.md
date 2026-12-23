### reduce-index versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-8 | 56.45 | 65.71 | 52.19 | 1.07× | 1.16× | 8/12 | 10/12 |
| distinct-one | 28.56 | 34.66 | 33.56 | 1.01× | 1.20× | 7/12 | 7/12 |
| users8 | 9.88 | 24.50 | 10.26 | 0.98× | 2.40× | 4/12 | 11/12 |
| distinct-hot | 11.33 | 20.31 | 10.27 | 1.21× | 2.04× | 9/12 | 12/12 |
| distinct-sparse | 7.27 | 7.51 | 6.75 | 1.08× | 1.09× | 7/12 | 9/12 |
| distinct-wide | 11.17 | 21.32 | 11.24 | 1.08× | 1.85× | 8/12 | 12/12 |
| pairs-refresh | 32.65 | 39.49 | 29.56 | 0.97× | 1.31× | 4/12 | 7/12 |
| pairs-counter | 23.92 | 45.74 | 28.72 | 1.01× | 1.70× | 6/12 | 12/12 |
| pairs-engine | 27.11 | 42.01 | 25.70 | 1.16× | 1.84× | 7/12 | 11/12 |
| pairs-regions | 27.31 | 23.83 | 26.59 | 0.98× | 0.84× | 6/12 | 2/12 |
| pairs-quantity | 709.99 | 738.54 | 707.87 | 1.00× | 0.91× | 6/12 | 3/12 |
| pairs-taxi | 195.21 | 111.31 | 188.24 | 1.02× | 0.60× | 8/12 | 1/12 |
| pairs-shuffled | 22.82 | 29.92 | 20.34 | 1.09× | 1.46× | 9/12 | 12/12 |
| pairs-runs | 8.20 | 18.04 | 7.52 | 1.05× | 2.33× | 10/12 | 12/12 |
| report-Q14-8 | 46.69 | 84.82 | 50.53 | 0.98× | 1.74× | 5/12 | 12/12 |
| report-Q11-8 | 10.48 | 13.74 | 9.65 | 1.06× | 1.41× | 8/12 | 11/12 |
| report-Q9-8 | 29.50 | 40.86 | 30.21 | 1.02× | 1.41× | 9/12 | 11/12 |
| report-Q14-100 | 496.21 | 1253.41 | 583.48 | 0.96× | 2.58× | 5/12 | 12/12 |
| report-Q11-100 | 54.22 | 150.40 | 56.83 | 1.00× | 2.37× | 6/12 | 12/12 |
| report-Q9-100 | 284.38 | 595.53 | 245.38 | 1.29× | 2.49× | 8/12 | 12/12 |

[index48-b](index48-b.csv)

