### active-span versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 217.43 | 434.86 | 213.14 | 1.00× | 1.93× | 12/24 | 24/24 |
| report-Q11-100 | 59.33 | 154.11 | 62.91 | 0.97× | 2.47× | 11/24 | 23/24 |
| report-Q14-100 | 420.14 | 975.91 | 418.84 | 1.07× | 2.32× | 17/24 | 24/24 |
| report-Q9-8 | 25.40 | 33.09 | 25.39 | 1.00× | 1.29× | 12/24 | 23/24 |
| report-Q11-8 | 9.12 | 13.75 | 9.48 | 0.97× | 1.43× | 9/24 | 23/24 |
| report-Q14-8 | 45.45 | 74.03 | 44.74 | 1.00× | 1.63× | 11/24 | 24/24 |
| pairs-runs | 8.14 | 17.54 | 7.82 | 0.99× | 2.21× | 11/24 | 24/24 |
| pairs-shuffled | 21.86 | 30.34 | 19.26 | 1.10× | 1.55× | 18/24 | 23/24 |
| pairs-taxi | 167.57 | 98.67 | 86.62 | 1.97× | 1.15× | 24/24 | 22/24 |
| pairs-quantity | 591.08 | 566.92 | 626.16 | 0.93× | 0.93× | 9/24 | 9/24 |
| pairs-regions | 21.60 | 17.55 | 18.43 | 1.16× | 0.95× | 21/24 | 7/24 |
| pairs-engine | 19.73 | 37.10 | 18.74 | 1.06× | 1.90× | 21/24 | 24/24 |
| pairs-counter | 15.50 | 33.26 | 15.90 | 0.98× | 1.91× | 10/24 | 24/24 |
| pairs-refresh | 24.70 | 36.13 | 19.26 | 1.29× | 1.81× | 22/24 | 24/24 |
| distinct-wide | 10.96 | 17.07 | 8.44 | 0.98× | 1.94× | 11/24 | 22/24 |
| distinct-sparse | 6.10 | 6.62 | 6.08 | 0.98× | 1.09× | 11/24 | 18/24 |
| distinct-hot | 9.01 | 17.23 | 9.01 | 1.01× | 1.94× | 13/24 | 24/24 |
| users8 | 9.34 | 24.64 | 9.64 | 1.00× | 2.60× | 12/24 | 24/24 |
| distinct-one | 23.28 | 27.99 | 23.32 | 1.03× | 1.20× | 16/24 | 24/24 |
| report-Q15-8 | 48.45 | 60.73 | 48.55 | 1.00× | 1.24× | 10/24 | 24/24 |

[active48-a](active48-a.csv) · [active48-b](active48-b.csv)

