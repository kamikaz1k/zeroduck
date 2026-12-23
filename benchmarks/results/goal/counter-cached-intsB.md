### counter-cached versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 458.29 | 970.72 | 475.25 | 0.99× | 2.07× | 3/8 | 8/8 |
| report-Q11-100 | 61.49 | 110.77 | 63.00 | 1.01× | 1.73× | 5/8 | 8/8 |
| report-Q9-100 | 250.59 | 392.94 | 258.14 | 0.97× | 1.59× | 4/8 | 8/8 |
| report-Q14-8 | 53.72 | 81.78 | 55.52 | 0.98× | 1.47× | 4/8 | 8/8 |
| report-Q11-8 | 10.03 | 14.23 | 9.76 | 1.03× | 1.45× | 6/8 | 8/8 |
| report-Q9-8 | 29.22 | 34.46 | 27.97 | 1.00× | 1.12× | 4/8 | 6/8 |
| distinct-sparse | 7.03 | 6.33 | 7.15 | 1.05× | 0.94× | 5/8 | 3/8 |
| distinct-one | 23.08 | 28.30 | 23.01 | 1.04× | 1.20× | 5/8 | 8/8 |
| distinct-hot | 9.43 | 17.23 | 9.37 | 1.00× | 1.87× | 4/8 | 8/8 |
| distinct-wide | 14.06 | 15.88 | 13.22 | 0.99× | 1.24× | 4/8 | 8/8 |
| pairs-shuffled | 20.56 | 28.06 | 20.56 | 1.01× | 1.34× | 4/8 | 8/8 |
| pairs-runs | 7.80 | 17.71 | 7.70 | 0.96× | 2.23× | 2/8 | 8/8 |

[counter46b](counter46b.csv)

