### read-ready versus v47 and DuckDB

Cold guest files, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q2 count | 14.03 | 32.32 | 14.10 | 1.00× | 2.24× | 4/8 | 8/8 |
| Q8 grouped count | 12.72 | 33.60 | 12.70 | 1.01× | 2.66× | 4/8 | 8/8 |
| Q37 URL ranking | 30.47 | 69.59 | 31.32 | 0.98× | 2.02× | 3/8 | 8/8 |
| Q38 Title ranking | 17.44 | 35.68 | 19.11 | 0.89× | 1.88× | 2/8 | 7/8 |
| Q5 distinct users | 148.05 | 376.41 | 164.51 | 0.95× | 2.66× | 3/8 | 8/8 |
| Q6 distinct phrases | 271.00 | 508.30 | 259.79 | 1.00× | 1.78× | 5/8 | 8/8 |
| Q13 phrase ranking | 298.91 | 491.22 | 343.21 | 0.90× | 1.41× | 2/8 | 8/8 |
| Q21 URL contains | 472.51 | 1965.44 | 638.40 | 0.82× | 3.27× | 3/8 | 7/8 |

[cold48-a](cold48-a.csv) · [cold48-b](cold48-b.csv)

