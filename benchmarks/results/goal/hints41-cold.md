### scan-normal versus v41 and DuckDB

Cold guest files, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v41 | DuckDB | Candidate | vs v41 | vs DuckDB | Wins vs v41 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q2 count | 13.90 | 33.48 | 73.62 | 0.19× | 0.44× | 0/4 | 0/4 |
| Q37 URL ranking | 39.31 | 91.09 | 40.37 | 0.95× | 2.28× | 1/4 | 4/4 |
| Q38 Title ranking | 23.29 | 52.46 | 37.85 | 0.52× | 1.77× | 0/4 | 3/4 |
| Q5 distinct users | 222.55 | 488.85 | 944.04 | 0.26× | 0.55× | 0/4 | 1/4 |
| Q6 distinct phrases | 377.97 | 673.73 | 1030.28 | 0.36× | 0.67× | 0/4 | 1/4 |
| Q21 URL contains | 1637.85 | 3282.10 | 4023.45 | 0.42× | 0.83× | 0/4 | 1/4 |

[hints41-cold](hints41-cold.csv)

