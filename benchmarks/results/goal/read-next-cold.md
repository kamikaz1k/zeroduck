### read-next versus v47 and DuckDB

Cold guest files, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q2 count | 14.03 | 32.32 | 14.28 | 0.97× | 2.25× | 3/8 | 8/8 |
| Q8 grouped count | 12.72 | 33.60 | 12.99 | 0.97× | 2.60× | 2/8 | 8/8 |
| Q37 URL ranking | 30.47 | 69.59 | 31.31 | 1.00× | 1.97× | 5/8 | 8/8 |
| Q38 Title ranking | 17.44 | 35.68 | 18.05 | 1.00× | 1.91× | 4/8 | 8/8 |
| Q5 distinct users | 148.05 | 376.41 | 135.72 | 1.02× | 2.68× | 4/8 | 8/8 |
| Q6 distinct phrases | 271.00 | 508.30 | 329.72 | 0.87× | 1.53× | 1/8 | 8/8 |
| Q13 phrase ranking | 298.91 | 491.22 | 390.80 | 0.73× | 1.40× | 2/8 | 6/8 |
| Q21 URL contains | 472.51 | 1965.44 | 629.21 | 0.80× | 3.30× | 1/8 | 8/8 |

[cold48-a](cold48-a.csv) · [cold48-b](cold48-b.csv)

