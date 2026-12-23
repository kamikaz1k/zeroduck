### read-ready versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q2 count | 25.08 | 62.09 | 26.43 | 0.92× | 2.51× | 3/8 | 8/8 |
| Q8 grouped count | 16.08 | 45.80 | 16.58 | 0.97× | 2.77× | 2/8 | 8/8 |
| Q37 URL ranking | 39.32 | 87.69 | 52.02 | 0.74× | 1.66× | 0/8 | 7/8 |
| Q38 Title ranking | 22.06 | 48.80 | 26.97 | 0.82× | 1.77× | 0/8 | 8/8 |
| Q5 distinct users | 197.35 | 366.04 | 191.21 | 0.98× | 1.90× | 3/8 | 8/8 |
| Q6 distinct phrases | 351.41 | 509.27 | 348.87 | 0.98× | 1.61× | 3/8 | 8/8 |
| Q13 phrase ranking | 360.81 | 469.08 | 346.26 | 0.94× | 1.44× | 3/8 | 8/8 |
| Q21 URL contains | 1024.84 | 1896.63 | 951.57 | 1.03× | 1.87× | 5/8 | 8/8 |

[host48-a](host48-a.csv) · [host48-b](host48-b.csv)

