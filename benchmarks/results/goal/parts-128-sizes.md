### parts-128 versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 226.55 | 463.67 | 229.43 | 0.99× | 1.92× | 9/20 | 20/20 |
| report-Q11-100 | 59.33 | 130.05 | 56.34 | 1.03× | 2.28× | 12/20 | 20/20 |
| report-Q14-100 | 492.94 | 954.98 | 467.84 | 1.01× | 2.08× | 10/20 | 20/20 |
| report-Q9-8 | 26.24 | 34.58 | 28.10 | 0.96× | 1.20× | 6/20 | 19/20 |
| report-Q11-8 | 10.30 | 14.32 | 9.85 | 1.00× | 1.40× | 10/20 | 20/20 |
| report-Q14-8 | 49.15 | 78.85 | 50.12 | 0.99× | 1.58× | 8/20 | 20/20 |
| pairs-runs | 7.70 | 16.56 | 8.19 | 0.90× | 1.98× | 4/20 | 20/20 |
| pairs-shuffled | 24.47 | 36.76 | 26.30 | 0.87× | 1.21× | 6/20 | 16/20 |
| pairs-taxi | 171.56 | 100.93 | 169.13 | 1.05× | 0.58× | 14/20 | 1/20 |
| pairs-quantity | 599.70 | 614.92 | 587.19 | 1.02× | 1.01× | 11/20 | 11/20 |
| pairs-regions | 25.35 | 25.40 | 27.42 | 0.96× | 0.77× | 7/20 | 4/20 |
| pairs-engine | 21.98 | 39.07 | 24.70 | 0.92× | 1.63× | 4/20 | 19/20 |
| pairs-counter | 21.17 | 38.17 | 19.14 | 0.97× | 2.04× | 9/20 | 18/20 |
| pairs-refresh | 25.44 | 35.76 | 25.55 | 1.03× | 1.39× | 13/20 | 19/20 |
| distinct-wide | 11.32 | 19.84 | 11.83 | 1.00× | 1.76× | 10/20 | 20/20 |
| distinct-sparse | 5.82 | 6.77 | 6.19 | 0.93× | 1.07× | 5/20 | 15/20 |
| distinct-hot | 9.58 | 18.39 | 9.87 | 0.95× | 1.83× | 5/20 | 20/20 |
| users8 | 9.34 | 24.33 | 9.97 | 0.97× | 2.47× | 9/20 | 20/20 |

[parts47-a](parts47-a.csv) · [parts47-b](parts47-b.csv)

