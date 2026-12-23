### parts-128 versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| users8 | 9.66 | 25.06 | 9.29 | 1.01× | 2.51× | 5/10 | 10/10 |
| distinct-hot | 9.56 | 18.39 | 10.06 | 0.95× | 1.83× | 2/10 | 10/10 |
| distinct-sparse | 5.89 | 7.05 | 6.28 | 0.92× | 1.09× | 2/10 | 8/10 |
| distinct-wide | 10.18 | 20.18 | 11.83 | 0.97× | 1.80× | 4/10 | 10/10 |
| pairs-refresh | 34.36 | 41.74 | 27.46 | 1.12× | 1.44× | 8/10 | 9/10 |
| pairs-counter | 17.92 | 33.26 | 17.10 | 1.02× | 2.04× | 5/10 | 10/10 |
| pairs-engine | 23.91 | 47.03 | 29.03 | 0.77× | 1.54× | 2/10 | 9/10 |
| pairs-regions | 23.53 | 24.65 | 24.75 | 1.02× | 0.89× | 5/10 | 3/10 |
| pairs-quantity | 617.22 | 605.88 | 577.91 | 1.06× | 1.02× | 6/10 | 6/10 |
| pairs-taxi | 165.89 | 98.87 | 169.13 | 1.04× | 0.59× | 7/10 | 1/10 |
| pairs-shuffled | 31.74 | 45.41 | 32.57 | 0.95× | 1.61× | 5/10 | 7/10 |
| pairs-runs | 7.55 | 17.35 | 8.19 | 0.90× | 2.04× | 1/10 | 10/10 |
| report-Q14-8 | 48.78 | 75.81 | 49.78 | 1.00× | 1.52× | 5/10 | 10/10 |
| report-Q11-8 | 12.03 | 14.55 | 11.78 | 1.04× | 1.38× | 6/10 | 10/10 |
| report-Q9-8 | 25.09 | 33.78 | 26.28 | 0.96× | 1.23× | 2/10 | 9/10 |
| report-Q14-100 | 478.46 | 954.98 | 461.55 | 1.03× | 2.16× | 6/10 | 10/10 |
| report-Q11-100 | 58.31 | 126.97 | 56.04 | 1.04× | 2.24× | 6/10 | 10/10 |
| report-Q9-100 | 223.97 | 515.43 | 225.00 | 0.99× | 2.07× | 5/10 | 10/10 |

[parts47-b](parts47-b.csv)

