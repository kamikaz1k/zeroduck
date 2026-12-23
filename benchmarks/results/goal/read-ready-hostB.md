### read-ready versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q21 URL contains | 1016.09 | 1950.20 | 935.00 | 1.06× | 2.03× | 3/4 | 4/4 |
| Q13 phrase ranking | 361.88 | 504.99 | 379.68 | 0.91× | 1.51× | 1/4 | 4/4 |
| Q6 distinct phrases | 330.18 | 509.27 | 322.32 | 0.98× | 1.61× | 1/4 | 4/4 |
| Q5 distinct users | 203.13 | 438.16 | 204.45 | 0.98× | 1.95× | 2/4 | 4/4 |
| Q38 Title ranking | 21.97 | 53.79 | 26.97 | 0.82× | 1.78× | 0/4 | 4/4 |
| Q37 URL ranking | 39.34 | 88.90 | 55.34 | 0.66× | 1.54× | 0/4 | 3/4 |
| Q8 grouped count | 16.42 | 63.29 | 17.30 | 0.93× | 2.69× | 0/4 | 4/4 |
| Q2 count | 27.29 | 64.20 | 28.80 | 0.91× | 2.23× | 1/4 | 4/4 |

[host48-b](host48-b.csv)

