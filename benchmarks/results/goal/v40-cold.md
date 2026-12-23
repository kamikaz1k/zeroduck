### v40 versus DuckDB

Cold guest files, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | DuckDB | v40 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| Q2 count | 49.09 | 23.01 | 2.55× | 8/8 |
| Q8 grouped count | 32.17 | 13.62 | 2.38× | 8/8 |
| Q37 URL ranking | 64.27 | 32.24 | 1.92× | 8/8 |
| Q38 Title ranking | 41.88 | 19.14 | 2.09× | 8/8 |
| Q5 distinct users | 399.77 | 173.31 | 2.49× | 8/8 |
| Q6 distinct phrases | 440.50 | 386.89 | 1.20× | 5/8 |
| Q13 phrase ranking | 459.25 | 378.37 | 1.28× | 7/8 |
| Q21 URL contains | 2281.13 | 794.94 | 3.08× | 8/8 |

[v40-cold-a](v40-cold-a.csv) · [v40-cold-b](v40-cold-b.csv)

