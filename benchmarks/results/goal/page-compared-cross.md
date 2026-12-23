### page-compared versus page-order and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | page-order | DuckDB | Candidate | vs page-order | vs DuckDB | Wins vs page-order | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 481.09 | 784.95 | 407.20 | 1.15× | 1.82× | 28/40 | 39/40 |
| report-Q14-100 | 498.88 | 1117.68 | 476.23 | 1.04× | 2.19× | 21/40 | 40/40 |
| report-Q11-100 | 59.56 | 129.09 | 55.73 | 1.09× | 2.30× | 30/40 | 40/40 |
| report-Q9-100 | 232.63 | 470.64 | 235.52 | 0.98× | 1.88× | 19/40 | 39/40 |
| Q6 distinct phrases | 269.46 | 484.12 | 268.91 | 1.01× | 1.67× | 21/40 | 39/40 |
| Q13 phrase ranking | 308.21 | 560.11 | 287.19 | 1.12× | 1.99× | 25/40 | 37/40 |
| report-Q9-8 | 27.99 | 35.96 | 30.11 | 0.99× | 1.24× | 19/40 | 34/40 |
| report-Q11-8 | 9.73 | 13.57 | 9.79 | 1.02× | 1.39× | 22/40 | 39/40 |
| report-Q14-8 | 52.22 | 84.49 | 49.90 | 1.06× | 1.72× | 30/40 | 40/40 |
| report-Q15-8 | 52.74 | 59.78 | 49.10 | 1.07× | 1.19× | 33/40 | 36/40 |
| composite-hot | 5.97 | 7.54 | 5.98 | 1.01× | 1.25× | 21/40 | 40/40 |
| composite-wide | 25.15 | 18.29 | 25.54 | 0.98× | 0.71× | 15/40 | 1/40 |
| mix-low | 15.88 | 11.36 | 15.77 | 1.01× | 0.66× | 22/40 | 1/40 |
| mix-high | 15.57 | 11.21 | 15.72 | 1.00× | 0.68× | 20/40 | 1/40 |
| mix-long | 16.55 | 15.94 | 16.12 | 1.01× | 0.99× | 23/40 | 17/40 |
| mix-dense | 10.59 | 5.48 | 10.43 | 1.02× | 0.52× | 24/40 | 1/40 |
| distinct-hot | 9.59 | 18.48 | 9.62 | 1.00× | 1.92× | 20/40 | 40/40 |
| distinct-sparse | 6.17 | 7.36 | 6.05 | 1.04× | 1.15× | 27/40 | 33/40 |
| distinct-wide | 12.23 | 21.61 | 10.57 | 1.05× | 2.00× | 22/40 | 40/40 |
| pairs-shuffled | 21.51 | 29.35 | 21.92 | 1.00× | 1.35× | 20/40 | 39/40 |

[cross47-a](cross47-a.csv) · [cross47-b](cross47-b.csv)

