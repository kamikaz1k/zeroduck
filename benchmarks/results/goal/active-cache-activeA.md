### active-cache versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 216.49 | 429.51 | 243.34 | 0.93× | 1.87× | 3/12 | 10/12 |
| report-Q11-100 | 59.95 | 149.31 | 63.51 | 1.02× | 2.53× | 8/12 | 11/12 |
| report-Q14-100 | 430.41 | 951.09 | 428.26 | 0.96× | 2.09× | 5/12 | 12/12 |
| report-Q9-8 | 26.63 | 38.74 | 28.88 | 0.99× | 1.25× | 6/12 | 10/12 |
| report-Q11-8 | 11.24 | 15.77 | 10.78 | 0.98× | 1.47× | 5/12 | 11/12 |
| report-Q14-8 | 45.76 | 73.90 | 46.01 | 0.99× | 1.60× | 5/12 | 12/12 |
| pairs-runs | 8.47 | 17.94 | 7.87 | 1.03× | 2.24× | 7/12 | 12/12 |
| pairs-shuffled | 20.94 | 28.45 | 18.85 | 1.10× | 1.46× | 10/12 | 12/12 |
| pairs-taxi | 166.29 | 97.49 | 82.06 | 1.93× | 1.21× | 11/12 | 10/12 |
| pairs-quantity | 621.56 | 518.07 | 621.43 | 0.97× | 0.84× | 5/12 | 2/12 |
| pairs-regions | 20.72 | 16.24 | 18.34 | 1.13× | 0.89× | 12/12 | 0/12 |
| pairs-engine | 21.96 | 37.55 | 19.80 | 1.08× | 1.96× | 12/12 | 12/12 |
| pairs-counter | 17.06 | 34.53 | 18.04 | 0.95× | 1.91× | 4/12 | 12/12 |
| pairs-refresh | 25.81 | 37.41 | 20.27 | 1.27× | 1.82× | 11/12 | 12/12 |
| distinct-wide | 11.16 | 17.09 | 8.56 | 1.00× | 1.94× | 7/12 | 12/12 |
| distinct-sparse | 5.88 | 6.49 | 5.59 | 1.04× | 1.16× | 8/12 | 12/12 |
| distinct-hot | 9.43 | 18.17 | 9.44 | 1.00× | 1.96× | 6/12 | 11/12 |
| users8 | 9.05 | 25.22 | 9.22 | 1.00× | 2.67× | 5/12 | 12/12 |
| distinct-one | 23.86 | 27.76 | 23.51 | 1.00× | 1.20× | 6/12 | 11/12 |
| report-Q15-8 | 51.47 | 63.34 | 55.68 | 0.95× | 1.21× | 4/12 | 10/12 |

[active48-a](active48-a.csv)

