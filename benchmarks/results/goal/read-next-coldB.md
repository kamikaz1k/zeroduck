### read-next versus v47 and DuckDB

Cold guest files, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q21 URL contains | 475.31 | 2074.68 | 629.21 | 0.80× | 3.30× | 1/4 | 4/4 |
| Q13 phrase ranking | 319.69 | 613.49 | 393.43 | 0.78× | 1.45× | 1/4 | 3/4 |
| Q6 distinct phrases | 287.87 | 521.50 | 317.12 | 0.86× | 1.45× | 1/4 | 4/4 |
| Q5 distinct users | 129.23 | 376.41 | 123.07 | 0.98× | 2.82× | 1/4 | 4/4 |
| Q38 Title ranking | 19.67 | 36.52 | 17.86 | 1.05× | 1.92× | 3/4 | 4/4 |
| Q37 URL ranking | 30.47 | 63.91 | 29.57 | 1.04× | 2.12× | 4/4 | 4/4 |
| Q8 grouped count | 12.71 | 33.15 | 13.83 | 0.92× | 2.40× | 1/4 | 4/4 |
| Q2 count | 14.86 | 34.31 | 14.28 | 1.05× | 2.41× | 2/4 | 4/4 |

[cold48-b](cold48-b.csv)

