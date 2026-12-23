### stamp-clear versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-8 | 49.18 | 59.34 | 48.52 | 1.01× | 1.21× | 14/20 | 20/20 |
| distinct-one | 24.78 | 34.66 | 25.05 | 0.99× | 1.31× | 8/20 | 17/20 |
| users8 | 9.28 | 23.94 | 9.40 | 0.97× | 2.44× | 8/20 | 20/20 |
| distinct-hot | 9.98 | 20.22 | 9.72 | 1.06× | 2.11× | 14/20 | 19/20 |
| distinct-sparse | 5.96 | 6.82 | 5.91 | 0.99× | 1.14× | 8/20 | 18/20 |
| distinct-wide | 10.02 | 17.11 | 8.66 | 1.08× | 1.95× | 12/20 | 19/20 |
| pairs-refresh | 25.14 | 35.19 | 24.06 | 1.06× | 1.45× | 15/20 | 20/20 |
| pairs-counter | 15.80 | 31.36 | 15.52 | 1.01× | 1.98× | 12/20 | 20/20 |
| pairs-engine | 21.70 | 38.39 | 20.41 | 1.08× | 1.84× | 17/20 | 20/20 |
| pairs-regions | 22.29 | 18.74 | 21.28 | 1.03× | 0.82× | 15/20 | 1/20 |
| pairs-quantity | 619.50 | 616.57 | 613.16 | 1.03× | 0.94× | 12/20 | 8/20 |
| pairs-taxi | 171.91 | 105.40 | 173.45 | 0.98× | 0.61× | 9/20 | 0/20 |
| pairs-shuffled | 22.44 | 37.16 | 20.95 | 1.09× | 1.51× | 15/20 | 20/20 |
| pairs-runs | 7.59 | 16.61 | 7.61 | 0.99× | 2.20× | 10/20 | 20/20 |
| report-Q14-8 | 46.17 | 79.05 | 46.27 | 0.99× | 1.60× | 9/20 | 20/20 |
| report-Q11-8 | 10.76 | 16.40 | 9.88 | 1.11× | 1.70× | 16/20 | 20/20 |
| report-Q9-8 | 25.95 | 32.73 | 25.33 | 1.00× | 1.29× | 11/20 | 19/20 |
| report-Q14-100 | 437.17 | 1234.26 | 480.21 | 0.97× | 2.49× | 8/20 | 19/20 |
| report-Q11-100 | 51.40 | 117.67 | 51.58 | 1.00× | 2.21× | 11/20 | 20/20 |
| report-Q9-100 | 246.77 | 432.13 | 266.97 | 0.94× | 1.86× | 8/20 | 18/20 |

[stamp48-b](stamp48-b.csv)

