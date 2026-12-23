### file-grain versus v41 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v41 | DuckDB | Candidate | vs v41 | vs DuckDB | Wins vs v41 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q2 count | 21.20 | 58.16 | 21.07 | 0.96× | 2.37× | 2/5 | 5/5 |
| Q8 grouped count | 18.85 | 54.90 | 18.95 | 1.01× | 2.61× | 3/5 | 5/5 |
| Q37 URL ranking | 121.97 | 106.66 | 42.47 | 2.79× | 2.37× | 4/5 | 4/5 |
| Q38 Title ranking | 43.91 | 64.40 | 23.16 | 1.93× | 2.57× | 5/5 | 5/5 |
| users8 | 58.48 | 39.15 | 14.53 | 4.03× | 2.65× | 5/5 | 5/5 |
| phrases8 | 150.58 | 67.09 | 41.19 | 3.62× | 1.67× | 5/5 | 5/5 |
| top8 | 156.26 | 69.96 | 47.38 | 3.15× | 1.47× | 5/5 | 5/5 |
| urlraw8 | 209.22 | 203.53 | 41.08 | 4.72× | 4.89× | 5/5 | 5/5 |
| titleraw8 | 723.46 | 470.87 | 90.76 | 8.59× | 5.19× | 5/5 | 5/5 |
| google8 | 735.53 | 228.43 | 82.60 | 9.07× | 2.69× | 5/5 | 5/5 |

[device41-control](device41-control.csv)

