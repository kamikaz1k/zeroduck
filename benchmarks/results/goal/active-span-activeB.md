### active-span versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-8 | 47.48 | 58.60 | 47.17 | 1.01× | 1.25× | 7/12 | 12/12 |
| distinct-one | 22.89 | 28.04 | 21.92 | 1.05× | 1.23× | 11/12 | 12/12 |
| users8 | 9.42 | 24.27 | 9.64 | 0.99× | 2.54× | 6/12 | 12/12 |
| distinct-hot | 8.76 | 16.99 | 8.82 | 1.00× | 1.94× | 6/12 | 12/12 |
| distinct-sparse | 7.04 | 7.12 | 6.28 | 1.07× | 1.15× | 7/12 | 9/12 |
| distinct-wide | 10.18 | 17.07 | 8.55 | 0.98× | 2.05× | 5/12 | 11/12 |
| pairs-refresh | 24.25 | 34.84 | 18.78 | 1.30× | 1.81× | 12/12 | 12/12 |
| pairs-counter | 15.34 | 31.24 | 15.43 | 1.00× | 1.90× | 6/12 | 12/12 |
| pairs-engine | 19.47 | 34.62 | 18.61 | 1.05× | 1.86× | 11/12 | 12/12 |
| pairs-regions | 22.71 | 20.01 | 18.68 | 1.19× | 1.01× | 10/12 | 7/12 |
| pairs-quantity | 579.67 | 591.33 | 654.66 | 0.90× | 1.01× | 4/12 | 6/12 |
| pairs-taxi | 169.05 | 102.30 | 86.09 | 2.11× | 1.22× | 12/12 | 11/12 |
| pairs-shuffled | 24.54 | 34.62 | 22.48 | 1.05× | 1.61× | 7/12 | 11/12 |
| pairs-runs | 8.06 | 16.57 | 8.07 | 1.00× | 2.13× | 6/12 | 12/12 |
| report-Q14-8 | 45.22 | 74.55 | 45.02 | 1.00× | 1.63× | 5/12 | 12/12 |
| report-Q11-8 | 8.56 | 12.63 | 9.12 | 0.95× | 1.42× | 3/12 | 12/12 |
| report-Q9-8 | 24.82 | 32.04 | 24.72 | 1.00× | 1.28× | 6/12 | 12/12 |
| report-Q14-100 | 418.27 | 979.50 | 400.14 | 1.07× | 2.39× | 9/12 | 12/12 |
| report-Q11-100 | 59.33 | 162.59 | 57.80 | 1.01× | 2.53× | 6/12 | 12/12 |
| report-Q9-100 | 232.14 | 443.06 | 212.62 | 1.02× | 2.02× | 7/12 | 12/12 |

[active48-b](active48-b.csv)

