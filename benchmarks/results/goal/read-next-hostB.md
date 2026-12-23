### read-next versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q21 URL contains | 1016.09 | 1950.20 | 1027.18 | 0.98× | 1.91× | 1/4 | 3/4 |
| Q13 phrase ranking | 361.88 | 504.99 | 452.75 | 0.75× | 1.10× | 1/4 | 2/4 |
| Q6 distinct phrases | 330.18 | 509.27 | 292.63 | 1.10× | 1.74× | 4/4 | 4/4 |
| Q5 distinct users | 203.13 | 438.16 | 249.96 | 0.81× | 1.61× | 1/4 | 4/4 |
| Q38 Title ranking | 21.97 | 53.79 | 22.78 | 0.96× | 2.12× | 1/4 | 4/4 |
| Q37 URL ranking | 39.34 | 88.90 | 45.74 | 0.87× | 1.90× | 0/4 | 4/4 |
| Q8 grouped count | 16.42 | 63.29 | 16.85 | 0.97× | 2.81× | 2/4 | 4/4 |
| Q2 count | 27.29 | 64.20 | 25.44 | 1.11× | 2.49× | 3/4 | 4/4 |

[host48-b](host48-b.csv)

