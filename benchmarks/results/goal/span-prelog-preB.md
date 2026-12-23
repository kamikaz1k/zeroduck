### span-prelog versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| distinct-one | 26.75 | 35.21 | 27.70 | 0.97× | 1.35× | 3/8 | 8/8 |
| distinct-hot | 17.40 | 32.57 | 12.37 | 0.99× | 2.06× | 4/8 | 8/8 |
| distinct-sparse | 15.61 | 15.91 | 22.31 | 0.71× | 0.63× | 3/8 | 3/8 |
| distinct-wide | 29.24 | 51.91 | 28.36 | 1.24× | 1.94× | 7/8 | 8/8 |
| report-Q11-8 | 25.06 | 34.70 | 27.57 | 0.94× | 1.33× | 4/8 | 8/8 |
| report-Q14-8 | 149.81 | 215.57 | 127.24 | 1.57× | 1.70× | 6/8 | 7/8 |
| report-Q9-8 | 65.97 | 91.52 | 67.64 | 0.97× | 1.36× | 4/8 | 6/8 |
| pairs-taxi | 224.09 | 159.83 | 248.22 | 1.01× | 0.57× | 4/8 | 0/8 |
| pairs-engine | 28.36 | 43.28 | 30.63 | 0.98× | 1.61× | 4/8 | 7/8 |
| pairs-regions | 30.24 | 27.76 | 36.02 | 0.96× | 0.91× | 3/8 | 2/8 |
| pairs-refresh | 30.54 | 56.04 | 34.26 | 0.95× | 1.48× | 3/8 | 8/8 |
| pairs-shuffled | 25.81 | 35.13 | 25.33 | 0.98× | 1.45× | 3/8 | 7/8 |
| pairs-runs | 7.53 | 17.05 | 8.00 | 0.93× | 2.10× | 2/8 | 8/8 |
| report-Q11-100 | 64.66 | 140.82 | 65.40 | 0.98× | 2.18× | 2/8 | 8/8 |
| report-Q14-100 | 711.72 | 1496.53 | 794.37 | 0.73× | 1.88× | 3/8 | 6/8 |
| report-Q9-100 | 274.78 | 646.02 | 295.37 | 1.10× | 2.13× | 5/8 | 8/8 |

[pre46-ab-b](pre46-ab-b.csv)

