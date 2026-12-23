### scan-file versus snap-dict and DuckDB

Cold guest files, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | snap-dict | DuckDB | Candidate | vs snap-dict | vs DuckDB | Wins vs snap-dict | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q2 count | 356.99 | 32.90 | 17.86 | 20.49× | 2.16× | 6/6 | 6/6 |
| Q8 grouped count | 143.31 | 34.83 | 13.54 | 10.91× | 2.61× | 6/6 | 6/6 |
| Q37 URL ranking | 120.96 | 60.47 | 41.13 | 2.43× | 1.46× | 6/6 | 5/6 |
| Q38 Title ranking | 71.40 | 37.58 | 23.34 | 3.37× | 1.51× | 6/6 | 6/6 |
| Q5 distinct users | 481.82 | 399.13 | 276.36 | 1.56× | 1.75× | 6/6 | 5/6 |
| Q6 distinct phrases | 950.51 | 572.42 | 450.85 | 1.47× | 1.12× | 6/6 | 4/6 |
| Q13 phrase ranking | 857.56 | 532.38 | 565.09 | 1.35× | 0.95× | 6/6 | 3/6 |
| Q21 URL contains | 1484.55 | 1621.68 | 732.29 | 2.07× | 2.23× | 6/6 | 6/6 |

[file-advice](file-advice.csv)

