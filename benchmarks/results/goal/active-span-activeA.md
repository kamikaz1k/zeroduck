### active-span versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 216.49 | 429.51 | 220.13 | 0.95× | 1.82× | 5/12 | 12/12 |
| report-Q11-100 | 59.95 | 149.31 | 69.67 | 0.97× | 2.28× | 5/12 | 11/12 |
| report-Q14-100 | 430.41 | 951.09 | 437.09 | 1.06× | 2.25× | 8/12 | 12/12 |
| report-Q9-8 | 26.63 | 38.74 | 27.00 | 1.00× | 1.29× | 6/12 | 11/12 |
| report-Q11-8 | 11.24 | 15.77 | 11.90 | 1.02× | 1.62× | 6/12 | 11/12 |
| report-Q14-8 | 45.76 | 73.90 | 44.32 | 1.00× | 1.62× | 6/12 | 12/12 |
| pairs-runs | 8.47 | 17.94 | 7.72 | 0.98× | 2.31× | 5/12 | 12/12 |
| pairs-shuffled | 20.94 | 28.45 | 18.75 | 1.12× | 1.50× | 11/12 | 12/12 |
| pairs-taxi | 166.29 | 97.49 | 90.31 | 1.89× | 1.10× | 12/12 | 11/12 |
| pairs-quantity | 621.56 | 518.07 | 584.17 | 0.95× | 0.86× | 5/12 | 3/12 |
| pairs-regions | 20.72 | 16.24 | 18.26 | 1.12× | 0.87× | 11/12 | 0/12 |
| pairs-engine | 21.96 | 37.55 | 18.82 | 1.07× | 1.93× | 10/12 | 12/12 |
| pairs-counter | 17.06 | 34.53 | 17.84 | 0.96× | 1.96× | 4/12 | 12/12 |
| pairs-refresh | 25.81 | 37.41 | 21.11 | 1.20× | 1.82× | 10/12 | 12/12 |
| distinct-wide | 11.16 | 17.09 | 8.32 | 0.99× | 1.89× | 6/12 | 11/12 |
| distinct-sparse | 5.88 | 6.49 | 6.03 | 0.96× | 1.06× | 4/12 | 9/12 |
| distinct-hot | 9.43 | 18.17 | 9.32 | 1.02× | 1.94× | 7/12 | 12/12 |
| users8 | 9.05 | 25.22 | 9.56 | 1.01× | 2.67× | 6/12 | 12/12 |
| distinct-one | 23.86 | 27.76 | 24.70 | 0.99× | 1.15× | 5/12 | 12/12 |
| report-Q15-8 | 51.47 | 63.34 | 51.86 | 0.97× | 1.21× | 3/12 | 12/12 |

[active48-a](active48-a.csv)

