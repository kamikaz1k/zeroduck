### dict-direct versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 486.12 | 850.26 | 473.22 | 1.01× | 1.84× | 6/12 | 12/12 |
| Q38 Title ranking | 13.03 | 35.63 | 13.09 | 0.98× | 2.60× | 3/12 | 12/12 |
| Q37 URL ranking | 25.77 | 53.87 | 25.70 | 1.01× | 2.06× | 8/12 | 12/12 |
| Hits regions | 3.97 | 8.76 | 3.94 | 1.00× | 2.13× | 6/12 | 12/12 |
| Q8 grouped count | 3.40 | 28.63 | 3.19 | 1.02× | 9.36× | 8/12 | 12/12 |
| Q5 distinct users | 108.59 | 300.09 | 107.12 | 0.98× | 2.74× | 4/12 | 12/12 |
| distinct-sparse | 7.02 | 6.72 | 7.22 | 0.98× | 0.95× | 4/12 | 4/12 |
| distinct-wide | 11.36 | 18.15 | 13.62 | 0.94× | 1.34× | 4/12 | 12/12 |
| distinct-hot | 9.25 | 18.07 | 9.62 | 0.99× | 1.91× | 3/12 | 12/12 |
| distinct-one | 22.96 | 28.14 | 24.24 | 0.98× | 1.17× | 2/12 | 9/12 |
| pairs-runs | 7.56 | 15.83 | 7.32 | 1.02× | 2.14× | 9/12 | 12/12 |
| pairs-shuffled | 21.35 | 27.85 | 21.49 | 0.99× | 1.30× | 5/12 | 11/12 |
| report-Q15-8 | 55.42 | 57.06 | 55.42 | 1.00× | 1.03× | 6/12 | 11/12 |
| report-Q14-8 | 54.67 | 79.98 | 52.43 | 1.05× | 1.45× | 9/12 | 11/12 |
| report-Q9-8 | 28.63 | 34.69 | 27.76 | 1.02× | 1.24× | 8/12 | 12/12 |
| report-Q11-8 | 9.66 | 12.83 | 9.06 | 1.09× | 1.35× | 10/12 | 12/12 |
| report-Q9-100 | 246.21 | 452.85 | 241.57 | 1.03× | 1.85× | 8/12 | 12/12 |
| report-Q11-100 | 61.27 | 115.71 | 52.87 | 1.16× | 2.13× | 12/12 | 12/12 |

[ids46b](ids46b.csv)

