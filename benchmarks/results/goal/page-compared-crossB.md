### page-compared versus page-order and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | page-order | DuckDB | Candidate | vs page-order | vs DuckDB | Wins vs page-order | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-shuffled | 21.95 | 29.39 | 21.39 | 1.02× | 1.36× | 11/20 | 20/20 |
| distinct-wide | 12.49 | 23.09 | 10.66 | 1.05× | 2.17× | 12/20 | 20/20 |
| distinct-sparse | 6.33 | 7.40 | 6.28 | 1.02× | 1.15× | 12/20 | 16/20 |
| distinct-hot | 10.21 | 19.54 | 10.26 | 1.00× | 1.90× | 9/20 | 20/20 |
| mix-dense | 10.75 | 5.50 | 10.41 | 1.01× | 0.52× | 11/20 | 1/20 |
| mix-long | 16.55 | 15.94 | 16.28 | 1.00× | 0.95× | 10/20 | 7/20 |
| mix-high | 15.56 | 10.65 | 15.56 | 1.01× | 0.67× | 12/20 | 0/20 |
| mix-low | 15.88 | 12.25 | 15.47 | 1.02× | 0.67× | 13/20 | 1/20 |
| composite-wide | 24.65 | 18.29 | 25.70 | 0.98× | 0.70× | 7/20 | 1/20 |
| composite-hot | 5.85 | 7.17 | 5.85 | 1.02× | 1.25× | 10/20 | 20/20 |
| report-Q15-8 | 52.55 | 58.35 | 49.03 | 1.07× | 1.18× | 15/20 | 17/20 |
| report-Q14-8 | 48.47 | 77.89 | 45.94 | 1.06× | 1.70× | 15/20 | 20/20 |
| report-Q11-8 | 9.48 | 13.17 | 9.11 | 1.03× | 1.42× | 13/20 | 19/20 |
| report-Q9-8 | 27.07 | 34.95 | 29.36 | 1.00× | 1.25× | 10/20 | 17/20 |
| Q13 phrase ranking | 282.04 | 486.29 | 274.67 | 1.08× | 1.67× | 13/20 | 19/20 |
| Q6 distinct phrases | 269.46 | 478.05 | 259.87 | 0.98× | 1.66× | 8/20 | 20/20 |
| report-Q9-100 | 223.93 | 482.80 | 232.69 | 0.94× | 1.87× | 7/20 | 19/20 |
| report-Q11-100 | 56.47 | 123.30 | 53.38 | 1.11× | 2.25× | 16/20 | 20/20 |
| report-Q14-100 | 512.31 | 1252.06 | 517.79 | 1.04× | 2.18× | 10/20 | 20/20 |
| report-Q15-100 | 547.71 | 880.09 | 467.65 | 1.26× | 2.01× | 14/20 | 20/20 |

[cross47-b](cross47-b.csv)

