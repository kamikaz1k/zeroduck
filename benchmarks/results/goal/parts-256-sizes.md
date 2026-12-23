### parts-256 versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 226.55 | 463.67 | 222.35 | 1.00× | 2.07× | 10/20 | 19/20 |
| report-Q11-100 | 59.33 | 130.05 | 61.03 | 1.02× | 2.25× | 13/20 | 20/20 |
| report-Q14-100 | 492.94 | 954.98 | 501.86 | 0.96× | 1.87× | 9/20 | 17/20 |
| report-Q9-8 | 26.24 | 34.58 | 28.20 | 0.91× | 1.16× | 4/20 | 19/20 |
| report-Q11-8 | 10.30 | 14.32 | 10.85 | 0.93× | 1.30× | 5/20 | 19/20 |
| report-Q14-8 | 49.15 | 78.85 | 49.47 | 0.99× | 1.57× | 7/20 | 20/20 |
| pairs-runs | 7.70 | 16.56 | 9.33 | 0.83× | 1.79× | 1/20 | 20/20 |
| pairs-shuffled | 24.47 | 36.76 | 34.97 | 0.66× | 0.95× | 3/20 | 9/20 |
| pairs-taxi | 171.56 | 100.93 | 164.67 | 1.04× | 0.60× | 13/20 | 2/20 |
| pairs-quantity | 599.70 | 614.92 | 669.06 | 0.91× | 1.01× | 6/20 | 10/20 |
| pairs-regions | 25.35 | 25.40 | 30.14 | 0.96× | 0.80× | 9/20 | 6/20 |
| pairs-engine | 21.98 | 39.07 | 24.89 | 0.89× | 1.63× | 4/20 | 19/20 |
| pairs-counter | 21.17 | 38.17 | 20.31 | 0.94× | 1.87× | 8/20 | 18/20 |
| pairs-refresh | 25.44 | 35.76 | 25.66 | 1.00× | 1.37× | 10/20 | 19/20 |
| distinct-wide | 11.32 | 19.84 | 15.36 | 0.78× | 1.59× | 4/20 | 18/20 |
| distinct-sparse | 5.82 | 6.77 | 7.00 | 0.84× | 0.98× | 3/20 | 6/20 |
| distinct-hot | 9.58 | 18.39 | 11.06 | 0.84× | 1.68× | 2/20 | 20/20 |
| users8 | 9.34 | 24.33 | 9.68 | 0.98× | 2.47× | 9/20 | 20/20 |

[parts47-a](parts47-a.csv) · [parts47-b](parts47-b.csv)

