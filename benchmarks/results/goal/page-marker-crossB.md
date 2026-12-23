### page-marker versus page-order and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | page-order | DuckDB | Candidate | vs page-order | vs DuckDB | Wins vs page-order | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-shuffled | 21.95 | 29.39 | 21.62 | 1.00× | 1.38× | 11/20 | 20/20 |
| distinct-wide | 12.49 | 23.09 | 13.96 | 0.93× | 1.82× | 9/20 | 20/20 |
| distinct-sparse | 6.33 | 7.40 | 6.27 | 1.04× | 1.16× | 12/20 | 17/20 |
| distinct-hot | 10.21 | 19.54 | 10.17 | 1.01× | 1.93× | 11/20 | 20/20 |
| mix-dense | 10.75 | 5.50 | 10.45 | 1.02× | 0.52× | 12/20 | 0/20 |
| mix-long | 16.55 | 15.94 | 16.23 | 0.99× | 0.95× | 9/20 | 6/20 |
| mix-high | 15.56 | 10.65 | 15.43 | 1.01× | 0.69× | 11/20 | 0/20 |
| mix-low | 15.88 | 12.25 | 16.81 | 0.99× | 0.66× | 10/20 | 1/20 |
| composite-wide | 24.65 | 18.29 | 24.67 | 1.01× | 0.73× | 11/20 | 1/20 |
| composite-hot | 5.85 | 7.17 | 6.06 | 0.94× | 1.23× | 5/20 | 20/20 |
| report-Q15-8 | 52.55 | 58.35 | 49.16 | 1.07× | 1.19× | 17/20 | 20/20 |
| report-Q14-8 | 48.47 | 77.89 | 46.00 | 1.07× | 1.69× | 16/20 | 20/20 |
| report-Q11-8 | 9.48 | 13.17 | 9.16 | 1.03× | 1.40× | 13/20 | 19/20 |
| report-Q9-8 | 27.07 | 34.95 | 27.24 | 0.99× | 1.27× | 8/20 | 19/20 |
| Q13 phrase ranking | 282.04 | 486.29 | 292.10 | 1.02× | 1.62× | 11/20 | 20/20 |
| Q6 distinct phrases | 269.46 | 478.05 | 272.37 | 1.02× | 1.69× | 11/20 | 19/20 |
| report-Q9-100 | 223.93 | 482.80 | 240.03 | 0.98× | 1.95× | 8/20 | 19/20 |
| report-Q11-100 | 56.47 | 123.30 | 53.29 | 1.07× | 2.28× | 13/20 | 20/20 |
| report-Q14-100 | 512.31 | 1252.06 | 503.82 | 1.09× | 2.31× | 11/20 | 20/20 |
| report-Q15-100 | 547.71 | 880.09 | 578.85 | 0.93× | 1.71× | 9/20 | 16/20 |

[cross47-b](cross47-b.csv)

