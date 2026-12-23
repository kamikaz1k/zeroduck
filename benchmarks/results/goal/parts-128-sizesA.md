### parts-128 versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 239.27 | 462.51 | 241.83 | 0.99× | 1.87× | 4/10 | 10/10 |
| report-Q11-100 | 65.51 | 134.04 | 62.72 | 1.03× | 2.35× | 6/10 | 10/10 |
| report-Q14-100 | 500.81 | 973.18 | 474.65 | 0.97× | 2.00× | 4/10 | 10/10 |
| report-Q9-8 | 28.84 | 35.29 | 28.80 | 0.98× | 1.15× | 4/10 | 10/10 |
| report-Q11-8 | 9.42 | 13.97 | 9.71 | 0.97× | 1.40× | 4/10 | 10/10 |
| report-Q14-8 | 51.81 | 83.12 | 50.37 | 0.98× | 1.61× | 3/10 | 10/10 |
| pairs-runs | 7.76 | 16.33 | 8.24 | 0.90× | 1.98× | 3/10 | 10/10 |
| pairs-shuffled | 21.02 | 30.86 | 24.90 | 0.84× | 1.20× | 1/10 | 9/10 |
| pairs-taxi | 206.48 | 102.34 | 171.89 | 1.05× | 0.58× | 7/10 | 0/10 |
| pairs-quantity | 599.70 | 631.72 | 597.56 | 1.00× | 0.97× | 5/10 | 5/10 |
| pairs-regions | 26.21 | 26.53 | 36.75 | 0.80× | 0.75× | 2/10 | 1/10 |
| pairs-engine | 21.17 | 37.46 | 21.64 | 0.97× | 1.69× | 2/10 | 10/10 |
| pairs-counter | 24.81 | 48.97 | 26.54 | 0.87× | 2.00× | 4/10 | 8/10 |
| pairs-refresh | 24.50 | 33.64 | 25.14 | 1.01× | 1.34× | 5/10 | 10/10 |
| distinct-wide | 12.21 | 18.63 | 11.22 | 1.06× | 1.75× | 6/10 | 10/10 |
| distinct-sparse | 5.82 | 6.55 | 6.19 | 0.96× | 1.04× | 3/10 | 7/10 |
| distinct-hot | 9.58 | 18.70 | 9.76 | 0.94× | 1.86× | 3/10 | 10/10 |
| users8 | 9.25 | 23.55 | 10.21 | 0.93× | 2.43× | 4/10 | 10/10 |

[parts47-a](parts47-a.csv)

