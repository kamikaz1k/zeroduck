### parts-512 versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| users8 | 9.66 | 25.06 | 9.73 | 0.98× | 2.58× | 4/10 | 10/10 |
| distinct-hot | 9.56 | 18.39 | 13.41 | 0.70× | 1.42× | 0/10 | 10/10 |
| distinct-sparse | 5.89 | 7.05 | 8.50 | 0.68× | 0.80× | 0/10 | 1/10 |
| distinct-wide | 10.18 | 20.18 | 14.95 | 0.63× | 1.42× | 2/10 | 9/10 |
| pairs-refresh | 34.36 | 41.74 | 32.37 | 0.96× | 1.30× | 4/10 | 8/10 |
| pairs-counter | 17.92 | 33.26 | 18.45 | 0.88× | 1.77× | 3/10 | 10/10 |
| pairs-engine | 23.91 | 47.03 | 27.80 | 0.93× | 1.62× | 1/10 | 9/10 |
| pairs-regions | 23.53 | 24.65 | 25.13 | 0.97× | 0.79× | 3/10 | 2/10 |
| pairs-quantity | 617.22 | 605.88 | 704.60 | 0.87× | 0.85× | 3/10 | 2/10 |
| pairs-taxi | 165.89 | 98.87 | 157.77 | 1.05× | 0.64× | 9/10 | 1/10 |
| pairs-shuffled | 31.74 | 45.41 | 37.53 | 0.74× | 1.03× | 3/10 | 6/10 |
| pairs-runs | 7.55 | 17.35 | 10.95 | 0.70× | 1.53× | 0/10 | 9/10 |
| report-Q14-8 | 48.78 | 75.81 | 49.61 | 1.01× | 1.48× | 6/10 | 10/10 |
| report-Q11-8 | 12.03 | 14.55 | 13.14 | 0.85× | 1.12× | 3/10 | 9/10 |
| report-Q9-8 | 25.09 | 33.78 | 27.65 | 0.93× | 1.19× | 1/10 | 9/10 |
| report-Q14-100 | 478.46 | 954.98 | 459.11 | 1.08× | 2.24× | 7/10 | 10/10 |
| report-Q11-100 | 58.31 | 126.97 | 61.87 | 0.95× | 2.10× | 3/10 | 10/10 |
| report-Q9-100 | 223.97 | 515.43 | 236.44 | 0.97× | 2.12× | 1/10 | 10/10 |

[parts47-b](parts47-b.csv)

