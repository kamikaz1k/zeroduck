### id-high versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 486.12 | 850.26 | 470.49 | 1.00× | 1.67× | 6/12 | 11/12 |
| Q38 Title ranking | 13.03 | 35.63 | 13.56 | 0.99× | 2.57× | 5/12 | 12/12 |
| Q37 URL ranking | 25.77 | 53.87 | 25.85 | 1.00× | 2.06× | 6/12 | 12/12 |
| Hits regions | 3.97 | 8.76 | 3.97 | 1.00× | 2.11× | 6/12 | 12/12 |
| Q8 grouped count | 3.40 | 28.63 | 3.14 | 1.01× | 9.17× | 7/12 | 12/12 |
| Q5 distinct users | 108.59 | 300.09 | 100.36 | 1.09× | 3.04× | 7/12 | 12/12 |
| distinct-sparse | 7.02 | 6.72 | 6.72 | 1.00× | 0.95× | 6/12 | 3/12 |
| distinct-wide | 11.36 | 18.15 | 12.43 | 0.98× | 1.35× | 5/12 | 12/12 |
| distinct-hot | 9.25 | 18.07 | 9.54 | 0.94× | 1.75× | 4/12 | 12/12 |
| distinct-one | 22.96 | 28.14 | 24.70 | 0.96× | 1.14× | 2/12 | 11/12 |
| pairs-runs | 7.56 | 15.83 | 7.41 | 1.02× | 2.09× | 7/12 | 12/12 |
| pairs-shuffled | 21.35 | 27.85 | 21.21 | 1.01× | 1.31× | 8/12 | 12/12 |
| report-Q15-8 | 55.42 | 57.06 | 55.88 | 1.00× | 1.03× | 6/12 | 10/12 |
| report-Q14-8 | 54.67 | 79.98 | 57.86 | 1.03× | 1.48× | 7/12 | 11/12 |
| report-Q9-8 | 28.63 | 34.69 | 29.08 | 0.99× | 1.22× | 6/12 | 12/12 |
| report-Q11-8 | 9.66 | 12.83 | 9.23 | 1.09× | 1.37× | 9/12 | 12/12 |
| report-Q9-100 | 246.21 | 452.85 | 249.02 | 1.05× | 2.01× | 8/12 | 12/12 |
| report-Q11-100 | 61.27 | 115.71 | 54.12 | 1.17× | 2.19× | 12/12 | 12/12 |

[ids46b](ids46b.csv)

