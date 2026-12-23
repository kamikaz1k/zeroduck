### ids-replay versus v36 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v36 | DuckDB | Candidate | vs v36 | vs DuckDB | Wins vs v36 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| bin-collide | 1.61 | 1.97 | 1.89 | 0.86× | 1.07× | 2/8 | 6/8 |
| bin-chain | 1.48 | 1.67 | 1.28 | 1.14× | 1.26× | 7/8 | 7/8 |
| bin-skew-32 | 90.23 | 9.60 | 11.93 | 7.14× | 0.94× | 8/8 | 2/8 |
| bin-skew-33 | 83.17 | 9.86 | 22.15 | 3.71× | 0.45× | 8/8 | 0/8 |
| bin-hot | 10.85 | 5.74 | 10.29 | 1.00× | 0.57× | 5/8 | 0/8 |
| bin-unique | 54.23 | 16.48 | 10.52 | 4.55× | 1.57× | 8/8 | 8/8 |
| bin-scatter | 9.71 | 6.23 | 3.74 | 2.56× | 1.63× | 8/8 | 8/8 |
| bin-signed | 13.43 | 5.00 | 4.48 | 2.92× | 1.09× | 8/8 | 7/8 |
| users4 | 21.60 | 18.73 | 10.64 | 2.03× | 1.78× | 8/8 | 8/8 |
| users8 | 27.41 | 23.53 | 11.24 | 2.43× | 2.06× | 8/8 | 8/8 |
| users16 | 79.21 | 43.70 | 17.50 | 4.59× | 2.44× | 8/8 | 8/8 |
| Q5 distinct users | 188.06 | 309.17 | 107.08 | 1.61× | 2.70× | 7/8 | 8/8 |

[ids-probe-bound](ids-probe-bound.csv)

