### reuse-bit versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 202.97 | 401.95 | 205.37 | 1.00× | 1.86× | 3/6 | 6/6 |
| report-Q11-100 | 64.52 | 142.60 | 71.56 | 0.97× | 2.05× | 2/6 | 6/6 |
| report-Q14-100 | 396.93 | 880.45 | 385.56 | 1.04× | 2.19× | 5/6 | 6/6 |
| report-Q9-8 | 25.92 | 33.12 | 25.39 | 1.01× | 1.28× | 3/6 | 6/6 |
| report-Q11-8 | 11.05 | 15.69 | 10.27 | 1.05× | 1.36× | 4/6 | 5/6 |
| report-Q14-8 | 52.13 | 93.50 | 55.65 | 0.92× | 1.54× | 1/6 | 6/6 |
| pairs-runs | 10.42 | 24.76 | 13.73 | 0.79× | 2.03× | 2/6 | 5/6 |
| pairs-shuffled | 23.94 | 32.02 | 21.55 | 1.07× | 1.48× | 5/6 | 5/6 |
| pairs-taxi | 173.62 | 102.62 | 88.83 | 1.87× | 1.10× | 5/6 | 4/6 |
| pairs-quantity | 769.97 | 621.72 | 608.66 | 1.10× | 0.91× | 5/6 | 2/6 |
| pairs-regions | 22.26 | 18.78 | 20.46 | 1.12× | 0.95× | 5/6 | 1/6 |
| pairs-engine | 21.29 | 39.01 | 20.96 | 1.02× | 1.96× | 4/6 | 6/6 |
| pairs-counter | 16.18 | 33.37 | 17.22 | 0.93× | 1.99× | 1/6 | 6/6 |
| pairs-refresh | 27.00 | 35.24 | 20.52 | 1.29× | 1.72× | 6/6 | 6/6 |
| distinct-wide | 9.17 | 17.35 | 9.52 | 1.04× | 1.84× | 4/6 | 5/6 |
| distinct-sparse | 5.86 | 8.13 | 6.40 | 1.04× | 1.35× | 3/6 | 6/6 |
| distinct-hot | 9.11 | 18.33 | 10.19 | 0.85× | 1.74× | 1/6 | 6/6 |
| users8 | 9.43 | 23.48 | 9.20 | 1.01× | 2.49× | 3/6 | 6/6 |
| distinct-one | 24.24 | 32.49 | 24.68 | 0.94× | 1.15× | 2/6 | 5/6 |
| report-Q15-8 | 51.34 | 58.45 | 51.31 | 0.99× | 1.14× | 2/6 | 6/6 |

[cache47-a](cache47-a.csv)

