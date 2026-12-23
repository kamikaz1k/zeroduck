### scan-normal versus v41 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v41 | DuckDB | Candidate | vs v41 | vs DuckDB | Wins vs v41 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q2 count | 17.05 | 47.70 | 19.81 | 0.86× | 2.42× | 0/5 | 5/5 |
| Q37 URL ranking | 119.32 | 84.21 | 38.59 | 3.11× | 2.18× | 5/5 | 5/5 |
| Q38 Title ranking | 40.98 | 52.72 | 22.45 | 1.80× | 2.42× | 5/5 | 5/5 |
| users8 | 57.45 | 34.84 | 15.14 | 3.82× | 2.15× | 5/5 | 5/5 |
| phrases8 | 154.46 | 49.30 | 40.83 | 3.52× | 1.25× | 5/5 | 5/5 |
| top8 | 150.98 | 68.26 | 42.46 | 3.70× | 1.61× | 5/5 | 5/5 |
| google8 | 764.80 | 184.25 | 85.24 | 8.96× | 2.16× | 5/5 | 5/5 |

[hints41-apple](hints41-apple.csv)

