### active-cache versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 217.43 | 434.86 | 232.12 | 0.99× | 1.88× | 9/24 | 22/24 |
| report-Q11-100 | 59.33 | 154.11 | 61.40 | 1.02× | 2.54× | 14/24 | 23/24 |
| report-Q14-100 | 420.14 | 975.91 | 408.03 | 0.99× | 2.22× | 12/24 | 24/24 |
| report-Q9-8 | 25.40 | 33.09 | 25.88 | 0.98× | 1.29× | 9/24 | 22/24 |
| report-Q11-8 | 9.12 | 13.75 | 9.14 | 1.00× | 1.44× | 12/24 | 23/24 |
| report-Q14-8 | 45.45 | 74.03 | 45.05 | 1.00× | 1.61× | 11/24 | 24/24 |
| pairs-runs | 8.14 | 17.54 | 7.77 | 1.03× | 2.27× | 16/24 | 24/24 |
| pairs-shuffled | 21.86 | 30.34 | 19.08 | 1.11× | 1.55× | 19/24 | 24/24 |
| pairs-taxi | 167.57 | 98.67 | 87.57 | 1.94× | 1.18× | 23/24 | 19/24 |
| pairs-quantity | 591.08 | 566.92 | 644.05 | 0.95× | 0.86× | 10/24 | 6/24 |
| pairs-regions | 21.60 | 17.55 | 18.96 | 1.14× | 0.92× | 23/24 | 6/24 |
| pairs-engine | 19.73 | 37.10 | 18.75 | 1.07× | 1.92× | 21/24 | 24/24 |
| pairs-counter | 15.50 | 33.26 | 16.13 | 1.00× | 1.96× | 12/24 | 24/24 |
| pairs-refresh | 24.70 | 36.13 | 19.12 | 1.29× | 1.82× | 22/24 | 24/24 |
| distinct-wide | 10.96 | 17.07 | 9.07 | 1.00× | 1.94× | 12/24 | 24/24 |
| distinct-sparse | 6.10 | 6.62 | 5.77 | 1.04× | 1.13× | 15/24 | 19/24 |
| distinct-hot | 9.01 | 17.23 | 8.93 | 1.02× | 1.97× | 14/24 | 23/24 |
| users8 | 9.34 | 24.64 | 9.55 | 0.99× | 2.54× | 10/24 | 24/24 |
| distinct-one | 23.28 | 27.99 | 24.38 | 1.00× | 1.17× | 11/24 | 23/24 |
| report-Q15-8 | 48.45 | 60.73 | 49.76 | 0.98× | 1.20× | 9/24 | 22/24 |

[active48-a](active48-a.csv) · [active48-b](active48-b.csv)

