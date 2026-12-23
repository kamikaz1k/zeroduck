### parts-256 versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 239.27 | 462.51 | 236.39 | 1.02× | 1.98× | 6/10 | 9/10 |
| report-Q11-100 | 65.51 | 134.04 | 64.58 | 1.06× | 2.34× | 7/10 | 10/10 |
| report-Q14-100 | 500.81 | 973.18 | 660.45 | 0.75× | 1.49× | 4/10 | 8/10 |
| report-Q9-8 | 28.84 | 35.29 | 30.95 | 0.94× | 1.12× | 3/10 | 9/10 |
| report-Q11-8 | 9.42 | 13.97 | 10.06 | 0.93× | 1.33× | 2/10 | 9/10 |
| report-Q14-8 | 51.81 | 83.12 | 49.18 | 0.99× | 1.61× | 3/10 | 10/10 |
| pairs-runs | 7.76 | 16.33 | 9.33 | 0.84× | 1.78× | 1/10 | 10/10 |
| pairs-shuffled | 21.02 | 30.86 | 32.68 | 0.65× | 0.91× | 1/10 | 3/10 |
| pairs-taxi | 206.48 | 102.34 | 162.44 | 1.10× | 0.61× | 7/10 | 1/10 |
| pairs-quantity | 599.70 | 631.72 | 675.74 | 0.89× | 0.95× | 3/10 | 4/10 |
| pairs-regions | 26.21 | 26.53 | 31.33 | 0.86× | 0.75× | 3/10 | 3/10 |
| pairs-engine | 21.17 | 37.46 | 22.53 | 0.93× | 1.64× | 2/10 | 10/10 |
| pairs-counter | 24.81 | 48.97 | 28.08 | 0.87× | 1.94× | 4/10 | 8/10 |
| pairs-refresh | 24.50 | 33.64 | 25.01 | 0.98× | 1.34× | 3/10 | 10/10 |
| distinct-wide | 12.21 | 18.63 | 14.98 | 0.85× | 1.42× | 2/10 | 8/10 |
| distinct-sparse | 5.82 | 6.55 | 6.95 | 0.85× | 0.95× | 3/10 | 2/10 |
| distinct-hot | 9.58 | 18.70 | 11.44 | 0.81× | 1.63× | 2/10 | 10/10 |
| users8 | 9.25 | 23.55 | 9.60 | 0.97× | 2.39× | 3/10 | 10/10 |

[parts47-a](parts47-a.csv)

