### log-private versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 458.29 | 970.72 | 468.23 | 1.00× | 2.00× | 4/8 | 8/8 |
| report-Q11-100 | 61.49 | 110.77 | 64.24 | 0.99× | 1.80× | 4/8 | 8/8 |
| report-Q9-100 | 250.59 | 392.94 | 239.14 | 1.05× | 1.69× | 6/8 | 8/8 |
| report-Q14-8 | 53.72 | 81.78 | 60.79 | 1.00× | 1.40× | 4/8 | 8/8 |
| report-Q11-8 | 10.03 | 14.23 | 10.73 | 0.96× | 1.42× | 4/8 | 8/8 |
| report-Q9-8 | 29.22 | 34.46 | 28.93 | 1.01× | 1.17× | 4/8 | 6/8 |
| distinct-sparse | 7.03 | 6.33 | 6.65 | 1.01× | 0.94× | 5/8 | 1/8 |
| distinct-one | 23.08 | 28.30 | 23.05 | 1.02× | 1.22× | 5/8 | 6/8 |
| distinct-hot | 9.43 | 17.23 | 8.67 | 1.09× | 1.98× | 8/8 | 8/8 |
| distinct-wide | 14.06 | 15.88 | 12.78 | 1.09× | 1.42× | 5/8 | 8/8 |
| pairs-shuffled | 20.56 | 28.06 | 21.26 | 0.97× | 1.33× | 2/8 | 8/8 |
| pairs-runs | 7.80 | 17.71 | 8.17 | 0.96× | 2.21× | 2/8 | 8/8 |

[counter46b](counter46b.csv)

