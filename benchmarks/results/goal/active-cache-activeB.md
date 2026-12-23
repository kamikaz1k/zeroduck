### active-cache versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-8 | 47.48 | 58.60 | 47.29 | 1.00× | 1.20× | 5/12 | 12/12 |
| distinct-one | 22.89 | 28.04 | 24.56 | 1.00× | 1.14× | 5/12 | 12/12 |
| users8 | 9.42 | 24.27 | 9.98 | 0.97× | 2.45× | 5/12 | 12/12 |
| distinct-hot | 8.76 | 16.99 | 8.68 | 1.03× | 1.98× | 8/12 | 12/12 |
| distinct-sparse | 7.04 | 7.12 | 7.20 | 1.04× | 1.07× | 7/12 | 7/12 |
| distinct-wide | 10.18 | 17.07 | 9.90 | 0.93× | 1.84× | 5/12 | 12/12 |
| pairs-refresh | 24.25 | 34.84 | 18.48 | 1.29× | 1.80× | 11/12 | 12/12 |
| pairs-counter | 15.34 | 31.24 | 15.46 | 1.01× | 2.01× | 8/12 | 12/12 |
| pairs-engine | 19.47 | 34.62 | 18.44 | 1.06× | 1.88× | 9/12 | 12/12 |
| pairs-regions | 22.71 | 20.01 | 19.88 | 1.16× | 0.98× | 11/12 | 6/12 |
| pairs-quantity | 579.67 | 591.33 | 657.24 | 0.94× | 0.91× | 5/12 | 4/12 |
| pairs-taxi | 169.05 | 102.30 | 91.28 | 1.95× | 1.13× | 12/12 | 9/12 |
| pairs-shuffled | 24.54 | 34.62 | 19.80 | 1.12× | 1.62× | 9/12 | 12/12 |
| pairs-runs | 8.06 | 16.57 | 7.39 | 1.03× | 2.27× | 9/12 | 12/12 |
| report-Q14-8 | 45.22 | 74.55 | 44.89 | 1.00× | 1.64× | 6/12 | 12/12 |
| report-Q11-8 | 8.56 | 12.63 | 8.80 | 1.01× | 1.42× | 7/12 | 12/12 |
| report-Q9-8 | 24.82 | 32.04 | 25.26 | 0.98× | 1.29× | 3/12 | 12/12 |
| report-Q14-100 | 418.27 | 979.50 | 404.64 | 1.01× | 2.37× | 7/12 | 12/12 |
| report-Q11-100 | 59.33 | 162.59 | 57.50 | 0.98× | 2.56× | 6/12 | 12/12 |
| report-Q9-100 | 232.14 | 443.06 | 219.85 | 1.00× | 1.88× | 6/12 | 12/12 |

[active48-b](active48-b.csv)

