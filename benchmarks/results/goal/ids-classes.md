### ids-high versus v36 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v36 | DuckDB | Candidate | vs v36 | vs DuckDB | Wins vs v36 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| bin-unique | 42.77 | 17.19 | 45.41 | 1.04× | 0.38× | 6/10 | 0/10 |
| bin-cycle | 3.15 | 5.06 | 2.95 | 1.01× | 1.65× | 8/10 | 10/10 |
| bin-runs | 1.59 | 3.95 | 1.67 | 0.98× | 2.26× | 3/10 | 10/10 |
| bin-hot | 10.32 | 5.82 | 10.25 | 1.00× | 0.60× | 5/10 | 0/10 |
| bin-fill | 54.17 | 10.53 | 9.63 | 5.73× | 1.08× | 10/10 | 8/10 |
| bin-same-1 | 13.36 | 2.54 | 13.56 | 0.97× | 0.19× | 3/10 | 0/10 |
| bin-same-8 | 66.28 | 5.89 | 5.18 | 13.20× | 1.07× | 10/10 | 8/10 |
| bin-same-32 | 57.11 | 10.24 | 9.64 | 6.10× | 1.10× | 10/10 | 7/10 |
| bin-same-33 | 57.83 | 10.64 | 10.28 | 5.83× | 1.04× | 10/10 | 6/10 |
| bin-same-65 | 59.00 | 15.70 | 17.43 | 3.41× | 0.92× | 10/10 | 3/10 |
| bin-chain | 1.41 | 1.35 | 1.16 | 1.20× | 1.15× | 10/10 | 9/10 |
| bin-plain | 9.38 | 3.71 | 10.11 | 0.93× | 0.36× | 3/10 | 0/10 |
| bin-mixed | 11.14 | 6.84 | 4.57 | 2.45× | 1.54× | 10/10 | 10/10 |
| bin-scatter | 10.02 | 6.02 | 3.70 | 2.68× | 1.62× | 10/10 | 10/10 |
| bin-signed | 13.62 | 5.06 | 4.34 | 3.10× | 1.21× | 10/10 | 10/10 |
| users4 | 20.59 | 17.28 | 10.41 | 1.99× | 1.63× | 10/10 | 10/10 |
| users8 | 28.14 | 23.86 | 11.34 | 2.43× | 2.10× | 10/10 | 10/10 |
| users16 | 87.01 | 46.00 | 19.28 | 4.73× | 2.41× | 10/10 | 10/10 |
| Q5 distinct users | 188.20 | 286.65 | 102.77 | 1.83× | 2.78× | 10/10 | 10/10 |
| distinct-counter | 5.57 | 30.62 | 5.78 | 0.97× | 5.33× | 1/10 | 10/10 |
| distinct-day | 2.92 | 32.10 | 2.91 | 0.95× | 11.55× | 4/10 | 10/10 |

[ids-classes](ids-classes.csv)

