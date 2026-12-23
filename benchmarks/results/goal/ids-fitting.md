### ids-step versus v36 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v36 | DuckDB | Candidate | vs v36 | vs DuckDB | Wins vs v36 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| users1 | 15.84 | 8.27 | 2.62 | 6.05× | 3.05× | 10/10 | 10/10 |
| users4 | 22.54 | 17.78 | 10.64 | 2.06× | 1.71× | 10/10 | 10/10 |
| users8 | 28.11 | 22.41 | 11.49 | 2.46× | 1.96× | 10/10 | 10/10 |
| users16 | 73.14 | 40.14 | 17.11 | 4.24× | 2.33× | 10/10 | 10/10 |
| users32 | 95.23 | 82.92 | 33.08 | 2.80× | 2.54× | 10/10 | 10/10 |
| users64 | 142.84 | 176.38 | 67.63 | 2.11× | 2.57× | 10/10 | 10/10 |
| Q5 distinct users | 210.37 | 328.90 | 108.91 | 1.79× | 2.90× | 10/10 | 10/10 |
| distinct-day | 2.66 | 31.42 | 3.79 | 0.72× | 8.19× | 0/10 | 10/10 |
| distinct-region | 28.54 | 60.72 | 25.88 | 1.12× | 2.36× | 9/10 | 10/10 |
| distinct-counter | 5.61 | 30.95 | 3.54 | 1.63× | 8.95× | 10/10 | 10/10 |
| distinct-quantity | 22.67 | 12.41 | 23.57 | 0.97× | 0.53× | 1/10 | 0/10 |

[ids-fitting](ids-fitting.csv)

