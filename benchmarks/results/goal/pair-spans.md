### pair-spans versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 253.51 | 400.27 | 238.91 | 1.03× | 1.63× | 7/10 | 10/10 |
| report-Q11-100 | 76.65 | 138.57 | 64.12 | 1.05× | 2.11× | 7/10 | 10/10 |
| report-Q9-8 | 29.59 | 33.56 | 32.78 | 0.98× | 1.08× | 3/10 | 8/10 |
| report-Q11-8 | 9.59 | 13.03 | 9.94 | 0.98× | 1.33× | 4/10 | 10/10 |
| pairs-runs | 7.63 | 16.43 | 7.40 | 1.01× | 2.27× | 6/10 | 9/10 |
| pairs-shuffled | 20.26 | 28.17 | 20.62 | 0.98× | 1.33× | 3/10 | 9/10 |
| users8 | 9.14 | 23.20 | 9.09 | 1.00× | 2.58× | 5/10 | 10/10 |
| Q5 distinct users | 104.23 | 292.30 | 104.53 | 1.00× | 2.93× | 5/10 | 10/10 |
| Q37 URL ranking | 27.44 | 57.80 | 27.47 | 0.98× | 2.10× | 4/10 | 10/10 |
| Q38 Title ranking | 13.13 | 37.07 | 13.64 | 1.00× | 2.65× | 5/10 | 10/10 |
| distinct-wide | 16.36 | 26.79 | 17.09 | 0.98× | 1.68× | 3/10 | 10/10 |
| distinct-one | 27.34 | 31.32 | 27.51 | 1.02× | 1.14× | 6/10 | 8/10 |
| distinct-hot | 9.95 | 18.72 | 9.73 | 1.05× | 1.90× | 7/10 | 10/10 |
| distinct-sparse | 6.85 | 6.70 | 7.02 | 1.01× | 0.95× | 6/10 | 4/10 |
| report-Q14-100 | 491.76 | 970.25 | 517.98 | 1.01× | 1.96× | 5/10 | 10/10 |

[offsets46](offsets46.csv)

