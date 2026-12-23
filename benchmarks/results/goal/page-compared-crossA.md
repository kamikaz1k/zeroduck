### page-compared versus page-order and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | page-order | DuckDB | Candidate | vs page-order | vs DuckDB | Wins vs page-order | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 424.46 | 622.24 | 386.34 | 1.09× | 1.54× | 14/20 | 19/20 |
| report-Q14-100 | 494.84 | 1095.02 | 462.69 | 1.04× | 2.24× | 11/20 | 20/20 |
| report-Q11-100 | 60.80 | 135.94 | 57.77 | 1.07× | 2.34× | 14/20 | 20/20 |
| report-Q9-100 | 246.81 | 453.74 | 240.52 | 1.02× | 1.89× | 12/20 | 20/20 |
| Q6 distinct phrases | 268.44 | 511.79 | 277.60 | 1.02× | 1.73× | 13/20 | 19/20 |
| Q13 phrase ranking | 345.30 | 785.98 | 312.17 | 1.20× | 2.17× | 12/20 | 18/20 |
| report-Q9-8 | 30.87 | 41.89 | 34.17 | 0.99× | 1.22× | 9/20 | 17/20 |
| report-Q11-8 | 10.23 | 13.88 | 9.84 | 0.99× | 1.35× | 9/20 | 20/20 |
| report-Q14-8 | 53.94 | 89.55 | 52.05 | 1.08× | 1.77× | 15/20 | 20/20 |
| report-Q15-8 | 52.80 | 60.42 | 49.10 | 1.08× | 1.22× | 18/20 | 19/20 |
| composite-hot | 6.35 | 7.59 | 6.22 | 1.01× | 1.24× | 11/20 | 20/20 |
| composite-wide | 25.63 | 18.18 | 25.40 | 0.98× | 0.72× | 8/20 | 0/20 |
| mix-low | 15.86 | 11.04 | 15.99 | 0.99× | 0.64× | 9/20 | 0/20 |
| mix-high | 15.82 | 11.63 | 15.82 | 0.97× | 0.69× | 8/20 | 1/20 |
| mix-long | 16.45 | 15.90 | 16.03 | 1.01× | 1.02× | 13/20 | 10/20 |
| mix-dense | 10.56 | 5.42 | 10.44 | 1.02× | 0.51× | 13/20 | 0/20 |
| distinct-hot | 9.06 | 17.59 | 9.06 | 1.00× | 1.93× | 11/20 | 20/20 |
| distinct-sparse | 6.15 | 7.05 | 5.93 | 1.06× | 1.14× | 15/20 | 17/20 |
| distinct-wide | 12.19 | 18.80 | 10.29 | 1.04× | 1.99× | 10/20 | 20/20 |
| pairs-shuffled | 21.33 | 28.86 | 22.34 | 0.99× | 1.32× | 9/20 | 19/20 |

[cross47-a](cross47-a.csv)

