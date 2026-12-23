### pair-vm versus v42 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v42 | DuckDB | Candidate | vs v42 | vs DuckDB | Wins vs v42 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 1048.95 | 672.75 | 703.96 | 1.57× | 0.91× | 6/6 | 1/6 |
| report-Q11-100 | 192.99 | 128.97 | 147.42 | 1.20× | 0.80× | 5/6 | 1/6 |
| report-Q14-100 | 1059.39 | 974.95 | 957.40 | 1.17× | 1.16× | 4/6 | 5/6 |
| report-Q15-100 | 1039.01 | 671.72 | 812.19 | 1.20× | 0.79× | 5/6 | 1/6 |

[pair-large](pair-large.csv)

