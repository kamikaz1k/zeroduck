### read-ready versus v47 and DuckDB

Cold guest files, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q21 URL contains | 475.31 | 2074.68 | 638.40 | 0.85× | 3.27× | 2/4 | 3/4 |
| Q13 phrase ranking | 319.69 | 613.49 | 329.28 | 1.01× | 1.55× | 2/4 | 4/4 |
| Q6 distinct phrases | 287.87 | 521.50 | 301.90 | 1.01× | 1.70× | 2/4 | 4/4 |
| Q5 distinct users | 129.23 | 376.41 | 145.11 | 0.93× | 2.66× | 0/4 | 4/4 |
| Q38 Title ranking | 19.67 | 36.52 | 23.67 | 0.84× | 1.88× | 1/4 | 3/4 |
| Q37 URL ranking | 30.47 | 63.91 | 30.41 | 1.01× | 1.94× | 2/4 | 4/4 |
| Q8 grouped count | 12.71 | 33.15 | 14.07 | 0.90× | 2.37× | 1/4 | 4/4 |
| Q2 count | 14.86 | 34.31 | 14.72 | 1.02× | 2.26× | 2/4 | 4/4 |

[cold48-b](cold48-b.csv)

