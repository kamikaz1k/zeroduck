### read-next versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q2 count | 25.08 | 62.09 | 25.44 | 0.99× | 2.65× | 4/8 | 8/8 |
| Q8 grouped count | 16.08 | 45.80 | 17.04 | 0.94× | 2.75× | 2/8 | 8/8 |
| Q37 URL ranking | 39.32 | 87.69 | 40.17 | 0.92× | 2.03× | 2/8 | 8/8 |
| Q38 Title ranking | 22.06 | 48.80 | 22.04 | 1.00× | 2.14× | 4/8 | 8/8 |
| Q5 distinct users | 197.35 | 366.04 | 226.84 | 0.85× | 1.69× | 2/8 | 8/8 |
| Q6 distinct phrases | 351.41 | 509.27 | 312.56 | 1.02× | 1.74× | 5/8 | 8/8 |
| Q13 phrase ranking | 360.81 | 469.08 | 347.84 | 0.96× | 1.34× | 4/8 | 6/8 |
| Q21 URL contains | 1024.84 | 1896.63 | 1006.07 | 1.01× | 1.78× | 4/8 | 7/8 |

[host48-a](host48-a.csv) · [host48-b](host48-b.csv)

