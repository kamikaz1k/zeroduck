### file-grain versus v41 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v41 | DuckDB | Candidate | vs v41 | vs DuckDB | Wins vs v41 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q2 count | 15.96 | 45.90 | 18.42 | 0.89× | 2.49× | 0/5 | 5/5 |
| Q8 grouped count | 15.72 | 42.71 | 17.53 | 0.89× | 2.51× | 0/5 | 5/5 |
| Q37 URL ranking | 114.05 | 86.99 | 41.68 | 2.74× | 2.09× | 5/5 | 5/5 |
| Q38 Title ranking | 39.40 | 43.77 | 22.34 | 1.75× | 1.99× | 5/5 | 5/5 |
| users8 | 57.13 | 31.43 | 14.56 | 4.08× | 2.10× | 5/5 | 4/5 |
| phrases8 | 136.90 | 45.44 | 36.92 | 3.67× | 1.21× | 5/5 | 5/5 |
| top8 | 141.08 | 49.27 | 41.76 | 3.39× | 1.19× | 5/5 | 4/5 |
| urlraw8 | 178.04 | 130.68 | 37.57 | 4.66× | 3.51× | 5/5 | 5/5 |
| titleraw8 | 720.21 | 319.76 | 83.84 | 8.17× | 3.92× | 5/5 | 5/5 |
| google8 | 700.68 | 160.29 | 86.23 | 8.18× | 1.86× | 5/5 | 4/5 |

[device41-apple](device41-apple.csv)

