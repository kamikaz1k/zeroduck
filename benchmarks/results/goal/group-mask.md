### group-mask versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 253.51 | 400.27 | 233.30 | 1.08× | 1.69× | 6/10 | 10/10 |
| report-Q11-100 | 76.65 | 138.57 | 65.87 | 1.07× | 2.11× | 7/10 | 10/10 |
| report-Q9-8 | 29.59 | 33.56 | 28.20 | 1.06× | 1.20× | 7/10 | 8/10 |
| report-Q11-8 | 9.59 | 13.03 | 9.31 | 1.02× | 1.34× | 6/10 | 10/10 |
| pairs-runs | 7.63 | 16.43 | 7.83 | 1.02× | 2.14× | 6/10 | 10/10 |
| pairs-shuffled | 20.26 | 28.17 | 21.25 | 0.98× | 1.31× | 3/10 | 10/10 |
| users8 | 9.14 | 23.20 | 9.14 | 1.01× | 2.55× | 5/10 | 10/10 |
| Q5 distinct users | 104.23 | 292.30 | 113.54 | 0.94× | 2.79× | 3/10 | 10/10 |
| Q37 URL ranking | 27.44 | 57.80 | 27.65 | 0.98× | 2.03× | 5/10 | 10/10 |
| Q38 Title ranking | 13.13 | 37.07 | 13.98 | 0.98× | 2.64× | 5/10 | 10/10 |
| distinct-wide | 16.36 | 26.79 | 17.74 | 0.91× | 1.43× | 4/10 | 9/10 |
| distinct-one | 27.34 | 31.32 | 26.75 | 0.97× | 1.15× | 4/10 | 7/10 |
| distinct-hot | 9.95 | 18.72 | 9.62 | 1.05× | 1.91× | 8/10 | 9/10 |
| distinct-sparse | 6.85 | 6.70 | 6.68 | 1.02× | 1.03× | 6/10 | 7/10 |
| report-Q14-100 | 491.76 | 970.25 | 517.86 | 1.00× | 1.91× | 5/10 | 10/10 |

[offsets46](offsets46.csv)

