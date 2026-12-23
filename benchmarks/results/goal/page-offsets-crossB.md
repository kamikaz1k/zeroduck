### page-offsets versus page-order and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | page-order | DuckDB | Candidate | vs page-order | vs DuckDB | Wins vs page-order | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-shuffled | 21.95 | 29.39 | 22.12 | 0.99× | 1.35× | 10/20 | 20/20 |
| distinct-wide | 12.49 | 23.09 | 12.97 | 0.93× | 1.89× | 7/20 | 20/20 |
| distinct-sparse | 6.33 | 7.40 | 6.34 | 0.99× | 1.16× | 9/20 | 16/20 |
| distinct-hot | 10.21 | 19.54 | 9.92 | 1.04× | 1.95× | 12/20 | 20/20 |
| mix-dense | 10.75 | 5.50 | 10.50 | 1.02× | 0.54× | 11/20 | 1/20 |
| mix-long | 16.55 | 15.94 | 16.30 | 1.03× | 0.97× | 11/20 | 7/20 |
| mix-high | 15.56 | 10.65 | 15.86 | 0.97× | 0.66× | 8/20 | 0/20 |
| mix-low | 15.88 | 12.25 | 16.95 | 1.04× | 0.69× | 13/20 | 1/20 |
| composite-wide | 24.65 | 18.29 | 24.97 | 1.01× | 0.72× | 11/20 | 1/20 |
| composite-hot | 5.85 | 7.17 | 5.80 | 0.98× | 1.22× | 7/20 | 20/20 |
| report-Q15-8 | 52.55 | 58.35 | 48.83 | 1.08× | 1.20× | 19/20 | 19/20 |
| report-Q14-8 | 48.47 | 77.89 | 49.18 | 0.99× | 1.56× | 6/20 | 18/20 |
| report-Q11-8 | 9.48 | 13.17 | 9.45 | 0.96× | 1.34× | 9/20 | 17/20 |
| report-Q9-8 | 27.07 | 34.95 | 28.21 | 1.00× | 1.25× | 10/20 | 20/20 |
| Q13 phrase ranking | 282.04 | 486.29 | 280.03 | 1.02× | 1.59× | 11/20 | 17/20 |
| Q6 distinct phrases | 269.46 | 478.05 | 247.66 | 0.95× | 1.64× | 9/20 | 18/20 |
| report-Q9-100 | 223.93 | 482.80 | 227.80 | 0.97× | 2.09× | 8/20 | 20/20 |
| report-Q11-100 | 56.47 | 123.30 | 56.54 | 0.99× | 2.08× | 8/20 | 20/20 |
| report-Q14-100 | 512.31 | 1252.06 | 531.54 | 0.95× | 2.11× | 7/20 | 19/20 |
| report-Q15-100 | 547.71 | 880.09 | 438.40 | 1.22× | 2.02× | 16/20 | 19/20 |

[cross47-b](cross47-b.csv)

