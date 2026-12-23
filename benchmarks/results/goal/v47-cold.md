### v47 versus DuckDB

Cold guest files, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | DuckDB | v47 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| Q2 count | 41.31 | 13.83 | 2.95× | 8/8 |
| Q8 grouped count | 37.17 | 13.54 | 2.62× | 8/8 |
| Q37 URL ranking | 87.38 | 53.08 | 1.99× | 8/8 |
| Q38 Title ranking | 63.49 | 35.63 | 1.98× | 6/8 |
| Q5 distinct users | 721.03 | 284.47 | 2.94× | 8/8 |
| Q6 distinct phrases | 1387.57 | 2333.10 | 0.62× | 3/8 |
| Q13 phrase ranking | 698.33 | 794.66 | 1.05× | 5/8 |
| Q21 URL contains | 9346.03 | 3250.10 | 2.88× | 8/8 |

[v47-cold-a](v47-cold-a.csv) · [v47-cold-b](v47-cold-b.csv)

