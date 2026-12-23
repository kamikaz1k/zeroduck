### span-prelog versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 305.21 | 586.82 | 318.28 | 1.04× | 1.95× | 9/16 | 14/16 |
| report-Q14-100 | 626.24 | 1637.63 | 760.07 | 1.01× | 2.52× | 8/16 | 13/16 |
| report-Q11-100 | 66.61 | 148.21 | 67.92 | 0.98× | 2.31× | 7/16 | 16/16 |
| pairs-runs | 7.95 | 18.76 | 8.28 | 0.98× | 2.23× | 7/16 | 16/16 |
| pairs-shuffled | 23.33 | 32.64 | 24.19 | 0.98× | 1.42× | 5/16 | 14/16 |
| pairs-refresh | 34.88 | 52.18 | 34.95 | 0.96× | 1.40× | 7/16 | 15/16 |
| pairs-regions | 27.70 | 23.34 | 26.98 | 0.96× | 0.89× | 7/16 | 4/16 |
| pairs-engine | 23.22 | 41.33 | 27.06 | 0.98× | 1.73× | 8/16 | 15/16 |
| pairs-taxi | 224.09 | 130.18 | 244.30 | 0.96× | 0.59× | 7/16 | 0/16 |
| report-Q9-8 | 37.98 | 49.33 | 36.93 | 0.97× | 1.24× | 8/16 | 13/16 |
| report-Q14-8 | 74.71 | 134.63 | 79.56 | 1.04× | 1.70× | 9/16 | 14/16 |
| report-Q11-8 | 22.19 | 29.57 | 24.19 | 1.01× | 1.36× | 9/16 | 14/16 |
| distinct-wide | 19.63 | 30.13 | 17.38 | 1.14× | 1.89× | 12/16 | 16/16 |
| distinct-sparse | 13.01 | 11.82 | 11.09 | 0.96× | 1.07× | 7/16 | 9/16 |
| distinct-hot | 17.40 | 34.18 | 13.61 | 0.99× | 2.04× | 8/16 | 16/16 |
| distinct-one | 27.62 | 35.37 | 27.76 | 0.99× | 1.27× | 8/16 | 14/16 |

[pre46-ab-a](pre46-ab-a.csv) · [pre46-ab-b](pre46-ab-b.csv)

