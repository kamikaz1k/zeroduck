### page-marker versus page-order and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | page-order | DuckDB | Candidate | vs page-order | vs DuckDB | Wins vs page-order | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 424.46 | 622.24 | 394.45 | 1.11× | 1.58× | 16/20 | 17/20 |
| report-Q14-100 | 494.84 | 1095.02 | 465.78 | 1.12× | 2.39× | 14/20 | 20/20 |
| report-Q11-100 | 60.80 | 135.94 | 55.77 | 1.11× | 2.38× | 17/20 | 20/20 |
| report-Q9-100 | 246.81 | 453.74 | 238.76 | 1.02× | 1.88× | 12/20 | 20/20 |
| Q6 distinct phrases | 268.44 | 511.79 | 304.17 | 0.94× | 1.69× | 8/20 | 20/20 |
| Q13 phrase ranking | 345.30 | 785.98 | 353.27 | 0.98× | 1.92× | 8/20 | 18/20 |
| report-Q9-8 | 30.87 | 41.89 | 33.43 | 0.99× | 1.23× | 8/20 | 16/20 |
| report-Q11-8 | 10.23 | 13.88 | 9.91 | 0.99× | 1.38× | 10/20 | 19/20 |
| report-Q14-8 | 53.94 | 89.55 | 51.55 | 1.03× | 1.71× | 12/20 | 18/20 |
| report-Q15-8 | 52.80 | 60.42 | 49.00 | 1.08× | 1.20× | 18/20 | 20/20 |
| composite-hot | 6.35 | 7.59 | 6.36 | 1.03× | 1.21× | 12/20 | 19/20 |
| composite-wide | 25.63 | 18.18 | 26.15 | 1.00× | 0.69× | 10/20 | 0/20 |
| mix-low | 15.86 | 11.04 | 15.72 | 0.97× | 0.63× | 7/20 | 0/20 |
| mix-high | 15.82 | 11.63 | 15.60 | 1.01× | 0.73× | 11/20 | 0/20 |
| mix-long | 16.45 | 15.90 | 15.93 | 1.02× | 1.01× | 14/20 | 11/20 |
| mix-dense | 10.56 | 5.42 | 10.42 | 1.01× | 0.51× | 11/20 | 0/20 |
| distinct-hot | 9.06 | 17.59 | 9.13 | 0.98× | 1.93× | 9/20 | 20/20 |
| distinct-sparse | 6.15 | 7.05 | 6.36 | 1.01× | 1.09× | 12/20 | 14/20 |
| distinct-wide | 12.19 | 18.80 | 13.57 | 0.92× | 1.64× | 8/20 | 19/20 |
| pairs-shuffled | 21.33 | 28.86 | 21.88 | 0.99× | 1.32× | 8/20 | 18/20 |

[cross47-a](cross47-a.csv)

