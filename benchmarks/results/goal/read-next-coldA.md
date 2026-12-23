### read-next versus v47 and DuckDB

Cold guest files, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q2 count | 13.53 | 31.48 | 15.33 | 0.89× | 1.98× | 1/4 | 4/4 |
| Q8 grouped count | 12.84 | 34.39 | 12.99 | 0.99× | 2.65× | 1/4 | 4/4 |
| Q37 URL ranking | 30.86 | 73.00 | 37.02 | 0.82× | 1.88× | 1/4 | 4/4 |
| Q38 Title ranking | 16.92 | 35.68 | 19.74 | 0.88× | 1.83× | 1/4 | 4/4 |
| Q5 distinct users | 171.05 | 459.60 | 148.03 | 1.16× | 2.35× | 3/4 | 4/4 |
| Q6 distinct phrases | 256.92 | 508.30 | 329.72 | 0.87× | 1.63× | 0/4 | 4/4 |
| Q13 phrase ranking | 286.54 | 463.13 | 388.39 | 0.72× | 1.33× | 1/4 | 3/4 |
| Q21 URL contains | 472.51 | 1633.74 | 708.49 | 0.71× | 2.77× | 0/4 | 4/4 |

[cold48-a](cold48-a.csv)

