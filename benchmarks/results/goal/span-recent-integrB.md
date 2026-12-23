### span-recent versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| distinct-one | 45.25 | 42.44 | 28.24 | 1.45× | 1.46× | 8/10 | 9/10 |
| distinct-wide | 17.52 | 23.91 | 12.70 | 1.43× | 2.01× | 7/10 | 9/10 |
| report-Q14-8 | 62.59 | 85.49 | 56.40 | 1.00× | 1.50× | 5/10 | 9/10 |
| report-Q11-8 | 11.91 | 20.68 | 14.54 | 1.09× | 1.49× | 7/10 | 9/10 |
| report-Q9-8 | 35.20 | 41.16 | 44.51 | 1.12× | 1.22× | 6/10 | 7/10 |
| pairs-regions | 26.19 | 19.41 | 20.36 | 1.22× | 0.95× | 6/10 | 3/10 |
| pairs-engine | 22.54 | 38.75 | 18.20 | 1.18× | 2.10× | 9/10 | 10/10 |
| pairs-counter | 20.34 | 31.94 | 16.91 | 1.20× | 1.85× | 9/10 | 10/10 |
| pairs-taxi | 177.10 | 115.52 | 88.41 | 2.23× | 1.29× | 9/10 | 9/10 |
| pairs-runs | 9.65 | 24.61 | 10.08 | 0.95× | 2.26× | 4/10 | 10/10 |
| pairs-shuffled | 31.04 | 50.21 | 30.10 | 0.94× | 1.45× | 3/10 | 9/10 |
| pairs-refresh | 28.64 | 40.01 | 22.97 | 1.22× | 1.80× | 8/10 | 10/10 |
| report-Q9-100 | 357.63 | 526.85 | 275.04 | 1.21× | 1.96× | 7/10 | 9/10 |

[integr46-b](integr46-b.csv)

