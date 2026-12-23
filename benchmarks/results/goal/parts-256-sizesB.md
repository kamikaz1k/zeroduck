### parts-256 versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| users8 | 9.66 | 25.06 | 9.81 | 1.02× | 2.58× | 6/10 | 10/10 |
| distinct-hot | 9.56 | 18.39 | 10.58 | 0.89× | 1.69× | 0/10 | 10/10 |
| distinct-sparse | 5.89 | 7.05 | 7.06 | 0.84× | 0.99× | 0/10 | 4/10 |
| distinct-wide | 10.18 | 20.18 | 15.36 | 0.78× | 1.61× | 2/10 | 10/10 |
| pairs-refresh | 34.36 | 41.74 | 26.08 | 1.26× | 1.53× | 7/10 | 9/10 |
| pairs-counter | 17.92 | 33.26 | 18.46 | 0.98× | 1.81× | 4/10 | 10/10 |
| pairs-engine | 23.91 | 47.03 | 30.45 | 0.75× | 1.51× | 2/10 | 9/10 |
| pairs-regions | 23.53 | 24.65 | 27.73 | 1.07× | 0.89× | 6/10 | 3/10 |
| pairs-quantity | 617.22 | 605.88 | 595.19 | 0.91× | 1.04× | 3/10 | 6/10 |
| pairs-taxi | 165.89 | 98.87 | 168.77 | 1.04× | 0.60× | 6/10 | 1/10 |
| pairs-shuffled | 31.74 | 45.41 | 36.43 | 0.76× | 1.23× | 2/10 | 6/10 |
| pairs-runs | 7.55 | 17.35 | 9.24 | 0.81× | 1.94× | 0/10 | 10/10 |
| report-Q14-8 | 48.78 | 75.81 | 49.52 | 0.99× | 1.52× | 4/10 | 10/10 |
| report-Q11-8 | 12.03 | 14.55 | 11.65 | 0.94× | 1.27× | 3/10 | 10/10 |
| report-Q9-8 | 25.09 | 33.78 | 27.37 | 0.91× | 1.20× | 1/10 | 10/10 |
| report-Q14-100 | 478.46 | 954.98 | 464.38 | 1.00× | 2.20× | 5/10 | 9/10 |
| report-Q11-100 | 58.31 | 126.97 | 57.15 | 1.01× | 2.17× | 6/10 | 10/10 |
| report-Q9-100 | 223.97 | 515.43 | 217.44 | 0.99× | 2.22× | 4/10 | 10/10 |

[parts47-b](parts47-b.csv)

