### scan-normal versus v41 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v41 | DuckDB | Candidate | vs v41 | vs DuckDB | Wins vs v41 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q2 count | 18.19 | 52.43 | 20.61 | 0.89× | 2.56× | 0/5 | 5/5 |
| Q37 URL ranking | 125.81 | 107.37 | 44.70 | 2.80× | 2.40× | 5/5 | 5/5 |
| Q38 Title ranking | 49.44 | 61.88 | 23.77 | 1.80× | 2.35× | 5/5 | 5/5 |
| users8 | 68.19 | 49.80 | 18.17 | 4.05× | 2.66× | 5/5 | 5/5 |
| phrases8 | 168.01 | 69.56 | 52.47 | 3.33× | 1.52× | 5/5 | 5/5 |
| top8 | 163.87 | 72.78 | 48.98 | 3.41× | 1.45× | 5/5 | 5/5 |
| google8 | 763.60 | 237.40 | 90.08 | 8.48× | 2.45× | 5/5 | 5/5 |

[hints41-control](hints41-control.csv)

