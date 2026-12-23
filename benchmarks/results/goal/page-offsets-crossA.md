### page-offsets versus page-order and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | page-order | DuckDB | Candidate | vs page-order | vs DuckDB | Wins vs page-order | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 424.46 | 622.24 | 387.07 | 1.14× | 1.56× | 16/20 | 20/20 |
| report-Q14-100 | 494.84 | 1095.02 | 515.44 | 1.00× | 2.12× | 10/20 | 20/20 |
| report-Q11-100 | 60.80 | 135.94 | 67.29 | 0.97× | 2.13× | 7/20 | 20/20 |
| report-Q9-100 | 246.81 | 453.74 | 235.94 | 1.00× | 1.96× | 10/20 | 20/20 |
| Q6 distinct phrases | 268.44 | 511.79 | 291.98 | 0.99× | 1.82× | 9/20 | 18/20 |
| Q13 phrase ranking | 345.30 | 785.98 | 361.54 | 0.99× | 1.97× | 10/20 | 19/20 |
| report-Q9-8 | 30.87 | 41.89 | 31.64 | 0.99× | 1.22× | 8/20 | 16/20 |
| report-Q11-8 | 10.23 | 13.88 | 10.46 | 0.95× | 1.31× | 8/20 | 20/20 |
| report-Q14-8 | 53.94 | 89.55 | 58.04 | 0.99× | 1.63× | 10/20 | 19/20 |
| report-Q15-8 | 52.80 | 60.42 | 49.41 | 1.08× | 1.19× | 13/20 | 18/20 |
| composite-hot | 6.35 | 7.59 | 6.25 | 1.05× | 1.22× | 14/20 | 20/20 |
| composite-wide | 25.63 | 18.18 | 25.25 | 0.98× | 0.70× | 7/20 | 1/20 |
| mix-low | 15.86 | 11.04 | 15.79 | 1.01× | 0.64× | 11/20 | 1/20 |
| mix-high | 15.82 | 11.63 | 15.82 | 0.98× | 0.73× | 9/20 | 0/20 |
| mix-long | 16.45 | 15.90 | 16.25 | 1.01× | 0.97× | 12/20 | 8/20 |
| mix-dense | 10.56 | 5.42 | 10.71 | 0.98× | 0.49× | 8/20 | 0/20 |
| distinct-hot | 9.06 | 17.59 | 9.11 | 1.01× | 1.96× | 14/20 | 20/20 |
| distinct-sparse | 6.15 | 7.05 | 6.05 | 1.01× | 1.12× | 12/20 | 14/20 |
| distinct-wide | 12.19 | 18.80 | 11.11 | 1.09× | 1.82× | 12/20 | 20/20 |
| pairs-shuffled | 21.33 | 28.86 | 22.59 | 0.98× | 1.34× | 8/20 | 18/20 |

[cross47-a](cross47-a.csv)

