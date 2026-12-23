### v46 versus DuckDB

Cold guest files, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | DuckDB | v46 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| Q2 count | 33.91 | 13.98 | 2.41× | 8/8 |
| Q8 grouped count | 38.69 | 13.30 | 2.82× | 8/8 |
| Q37 URL ranking | 83.80 | 39.81 | 1.92× | 8/8 |
| Q38 Title ranking | 53.24 | 23.72 | 2.08× | 8/8 |
| Q5 distinct users | 408.91 | 162.84 | 2.66× | 8/8 |
| Q6 distinct phrases | 413.10 | 308.48 | 1.43× | 7/8 |
| Q13 phrase ranking | 452.00 | 341.76 | 1.31× | 8/8 |
| Q21 URL contains | 1798.11 | 785.65 | 2.60× | 8/8 |

[v46-cold-a](v46-cold-a.csv) · [v46-cold-b](v46-cold-b.csv)

