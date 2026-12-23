### span-prelog versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 325.15 | 559.31 | 319.37 | 1.00× | 1.68× | 4/8 | 6/8 |
| report-Q14-100 | 570.03 | 1692.08 | 646.91 | 1.08× | 2.97× | 5/8 | 7/8 |
| report-Q11-100 | 87.08 | 157.25 | 72.22 | 1.05× | 2.35× | 5/8 | 8/8 |
| pairs-runs | 8.18 | 20.74 | 8.73 | 1.00× | 2.34× | 5/8 | 8/8 |
| pairs-shuffled | 22.92 | 32.31 | 22.88 | 0.98× | 1.42× | 2/8 | 7/8 |
| pairs-refresh | 35.83 | 46.76 | 37.83 | 0.99× | 1.40× | 4/8 | 7/8 |
| pairs-regions | 24.03 | 21.76 | 23.46 | 0.97× | 0.89× | 4/8 | 2/8 |
| pairs-engine | 22.13 | 39.06 | 22.46 | 0.98× | 1.84× | 4/8 | 8/8 |
| pairs-taxi | 216.00 | 129.98 | 244.30 | 0.93× | 0.62× | 3/8 | 0/8 |
| report-Q9-8 | 33.39 | 41.08 | 32.05 | 0.96× | 1.24× | 4/8 | 7/8 |
| report-Q14-8 | 52.13 | 87.80 | 52.37 | 0.98× | 1.70× | 3/8 | 7/8 |
| report-Q11-8 | 12.26 | 14.82 | 11.19 | 1.01× | 1.36× | 5/8 | 6/8 |
| distinct-wide | 13.36 | 21.85 | 10.69 | 1.05× | 1.89× | 5/8 | 8/8 |
| distinct-sparse | 6.97 | 7.43 | 6.72 | 1.01× | 1.11× | 4/8 | 6/8 |
| distinct-hot | 17.74 | 34.84 | 15.41 | 0.94× | 1.95× | 4/8 | 8/8 |
| distinct-one | 29.57 | 35.45 | 28.19 | 1.02× | 1.26× | 5/8 | 6/8 |

[pre46-ab-a](pre46-ab-a.csv)

