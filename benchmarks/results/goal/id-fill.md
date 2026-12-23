### id-fill versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 253.51 | 400.27 | 239.52 | 1.06× | 1.63× | 6/10 | 9/10 |
| report-Q11-100 | 76.65 | 138.57 | 60.96 | 1.10× | 2.25× | 8/10 | 10/10 |
| report-Q9-8 | 29.59 | 33.56 | 27.79 | 1.00× | 1.18× | 5/10 | 9/10 |
| report-Q11-8 | 9.59 | 13.03 | 9.67 | 1.03× | 1.40× | 6/10 | 10/10 |
| pairs-runs | 7.63 | 16.43 | 7.28 | 1.03× | 2.22× | 6/10 | 10/10 |
| pairs-shuffled | 20.26 | 28.17 | 20.58 | 0.99× | 1.35× | 5/10 | 10/10 |
| users8 | 9.14 | 23.20 | 8.97 | 1.02× | 2.65× | 6/10 | 10/10 |
| Q5 distinct users | 104.23 | 292.30 | 101.57 | 1.01× | 3.01× | 6/10 | 10/10 |
| Q37 URL ranking | 27.44 | 57.80 | 27.16 | 1.00× | 2.11× | 5/10 | 10/10 |
| Q38 Title ranking | 13.13 | 37.07 | 14.85 | 1.02× | 2.84× | 6/10 | 10/10 |
| distinct-wide | 16.36 | 26.79 | 18.02 | 0.99× | 1.55× | 5/10 | 8/10 |
| distinct-one | 27.34 | 31.32 | 27.15 | 1.02× | 1.17× | 5/10 | 9/10 |
| distinct-hot | 9.95 | 18.72 | 9.91 | 1.04× | 1.91× | 6/10 | 9/10 |
| distinct-sparse | 6.85 | 6.70 | 6.80 | 1.02× | 1.01× | 6/10 | 5/10 |
| report-Q14-100 | 491.76 | 970.25 | 596.14 | 0.93× | 1.75× | 5/10 | 10/10 |

[offsets46](offsets46.csv)

