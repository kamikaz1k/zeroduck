### read-ready versus v47 and DuckDB

Cold guest files, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q2 count | 13.53 | 31.48 | 13.57 | 1.00× | 2.21× | 2/4 | 4/4 |
| Q8 grouped count | 12.84 | 34.39 | 12.51 | 1.03× | 2.75× | 3/4 | 4/4 |
| Q37 URL ranking | 30.86 | 73.00 | 33.14 | 0.95× | 2.21× | 1/4 | 4/4 |
| Q38 Title ranking | 16.92 | 35.68 | 18.91 | 0.89× | 1.85× | 1/4 | 4/4 |
| Q5 distinct users | 171.05 | 459.60 | 172.53 | 1.07× | 2.73× | 3/4 | 4/4 |
| Q6 distinct phrases | 256.92 | 508.30 | 257.77 | 1.00× | 1.97× | 3/4 | 4/4 |
| Q13 phrase ranking | 286.54 | 463.13 | 360.98 | 0.85× | 1.19× | 0/4 | 4/4 |
| Q21 URL contains | 472.51 | 1633.74 | 579.15 | 0.81× | 3.07× | 1/4 | 4/4 |

[cold48-a](cold48-a.csv)

