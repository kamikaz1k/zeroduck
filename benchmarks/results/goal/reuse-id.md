### set-reuse versus v40 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v40 | DuckDB | Candidate | vs v40 | vs DuckDB | Wins vs v40 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| users1 | 4.88 | 8.84 | 3.33 | 1.48× | 2.53× | 7/9 | 9/9 |
| users4 | 10.30 | 18.77 | 9.21 | 1.16× | 2.04× | 8/9 | 9/9 |
| users8 | 10.95 | 24.10 | 9.28 | 1.16× | 2.68× | 9/9 | 9/9 |
| users16 | 16.77 | 44.48 | 15.57 | 1.09× | 2.83× | 9/9 | 9/9 |
| users32 | 36.28 | 95.35 | 36.37 | 0.98× | 2.62× | 4/9 | 8/9 |
| users64 | 69.18 | 184.01 | 68.61 | 1.02× | 2.64× | 6/9 | 9/9 |
| Q5 distinct users | 132.10 | 358.11 | 118.02 | 1.16× | 2.95× | 8/9 | 9/9 |
| bin-mixed | 5.82 | 9.07 | 5.00 | 1.20× | 1.81× | 7/9 | 8/9 |
| bin-collide | 1.87 | 1.62 | 1.80 | 1.05× | 0.94× | 6/9 | 3/9 |
| bin-skew-33 | 21.77 | 11.46 | 20.40 | 1.05× | 0.63× | 5/9 | 1/9 |
| bin-same-32 | 17.33 | 15.32 | 15.16 | 1.15× | 1.20× | 6/9 | 6/9 |
| distinct-quantity | 4.56 | 13.78 | 4.55 | 1.02× | 3.13× | 5/9 | 9/9 |

[reuse-id](reuse-id.csv)

