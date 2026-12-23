### carry-plain versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 234.96 | 444.71 | 259.45 | 0.95× | 1.76× | 2/12 | 12/12 |
| report-Q11-100 | 53.77 | 131.42 | 53.49 | 1.01× | 2.40× | 7/12 | 12/12 |
| report-Q14-100 | 399.61 | 860.95 | 403.26 | 0.97× | 2.18× | 4/12 | 12/12 |
| report-Q9-8 | 30.22 | 34.99 | 28.22 | 1.00× | 1.18× | 7/12 | 10/12 |
| report-Q11-8 | 9.68 | 13.79 | 9.95 | 1.03× | 1.43× | 6/12 | 12/12 |
| report-Q14-8 | 42.95 | 77.55 | 45.21 | 0.96× | 1.71× | 3/12 | 12/12 |
| pairs-runs | 7.71 | 17.67 | 8.16 | 0.98× | 2.19× | 4/12 | 12/12 |
| pairs-shuffled | 21.06 | 29.92 | 22.46 | 0.95× | 1.35× | 2/12 | 12/12 |
| pairs-taxi | 175.72 | 100.83 | 175.47 | 0.96× | 0.55× | 5/12 | 0/12 |
| pairs-quantity | 538.68 | 486.25 | 561.41 | 0.98× | 0.86× | 5/12 | 1/12 |
| pairs-regions | 20.80 | 16.30 | 21.30 | 0.99× | 0.77× | 3/12 | 0/12 |
| pairs-engine | 21.38 | 37.73 | 21.40 | 0.97× | 1.69× | 2/12 | 12/12 |
| pairs-counter | 16.01 | 31.12 | 17.30 | 0.96× | 1.89× | 3/12 | 12/12 |
| pairs-refresh | 24.55 | 33.19 | 26.49 | 0.94× | 1.26× | 1/12 | 12/12 |
| distinct-wide | 8.89 | 17.52 | 11.74 | 0.74× | 1.52× | 3/12 | 12/12 |
| distinct-sparse | 5.76 | 6.20 | 5.56 | 1.02× | 1.13× | 8/12 | 12/12 |
| distinct-hot | 9.88 | 20.67 | 10.51 | 0.95× | 1.91× | 3/12 | 12/12 |
| users8 | 9.97 | 25.56 | 10.37 | 0.96× | 2.39× | 5/12 | 12/12 |
| distinct-one | 22.91 | 26.45 | 22.59 | 1.00× | 1.17× | 6/12 | 11/12 |
| report-Q15-8 | 47.76 | 57.55 | 48.19 | 0.98× | 1.18× | 5/12 | 12/12 |

[carry48-a](carry48-a.csv)

