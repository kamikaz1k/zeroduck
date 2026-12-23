### v42 versus DuckDB

Cold guest files, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | DuckDB | v42 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| Q2 count | 32.41 | 13.58 | 2.43× | 8/8 |
| Q8 grouped count | 32.75 | 13.56 | 2.44× | 8/8 |
| Q37 URL ranking | 61.57 | 34.36 | 1.84× | 8/8 |
| Q38 Title ranking | 39.43 | 19.64 | 1.98× | 8/8 |
| Q5 distinct users | 346.25 | 158.72 | 2.31× | 8/8 |
| Q6 distinct phrases | 443.69 | 365.21 | 1.30× | 8/8 |
| Q13 phrase ranking | 459.13 | 365.84 | 1.18× | 5/8 |
| Q21 URL contains | 1728.38 | 585.09 | 2.67× | 8/8 |

[v42-cold-a](v42-cold-a.csv) · [v42-cold-b](v42-cold-b.csv)

