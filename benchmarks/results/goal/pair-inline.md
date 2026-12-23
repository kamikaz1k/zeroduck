### pair-primary versus pair-cache and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | pair-cache | DuckDB | Candidate | vs pair-cache | vs DuckDB | Wins vs pair-cache | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-8 | 78.44 | 62.79 | 70.28 | 1.12× | 0.90× | 8/9 | 3/9 |
| report-Q15-100 | 1085.01 | 823.49 | 619.38 | 1.45× | 1.26× | 8/9 | 6/9 |

[pair-inline](pair-inline.csv)

