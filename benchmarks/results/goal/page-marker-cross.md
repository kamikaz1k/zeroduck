### page-marker versus page-order and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | page-order | DuckDB | Candidate | vs page-order | vs DuckDB | Wins vs page-order | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 481.09 | 784.95 | 476.49 | 1.07× | 1.58× | 25/40 | 33/40 |
| report-Q14-100 | 498.88 | 1117.68 | 473.13 | 1.10× | 2.39× | 25/40 | 40/40 |
| report-Q11-100 | 59.56 | 129.09 | 55.08 | 1.07× | 2.33× | 30/40 | 40/40 |
| report-Q9-100 | 232.63 | 470.64 | 238.91 | 1.00× | 1.91× | 20/40 | 39/40 |
| Q6 distinct phrases | 269.46 | 484.12 | 276.97 | 0.98× | 1.69× | 19/40 | 39/40 |
| Q13 phrase ranking | 308.21 | 560.11 | 315.05 | 0.99× | 1.76× | 19/40 | 38/40 |
| report-Q9-8 | 27.99 | 35.96 | 27.67 | 0.99× | 1.25× | 16/40 | 35/40 |
| report-Q11-8 | 9.73 | 13.57 | 9.55 | 1.02× | 1.40× | 23/40 | 38/40 |
| report-Q14-8 | 52.22 | 84.49 | 48.74 | 1.05× | 1.69× | 28/40 | 38/40 |
| report-Q15-8 | 52.74 | 59.78 | 49.09 | 1.08× | 1.20× | 35/40 | 40/40 |
| composite-hot | 5.97 | 7.54 | 6.09 | 0.99× | 1.23× | 17/40 | 39/40 |
| composite-wide | 25.15 | 18.29 | 25.09 | 1.00× | 0.72× | 21/40 | 1/40 |
| mix-low | 15.88 | 11.36 | 15.87 | 0.98× | 0.66× | 17/40 | 1/40 |
| mix-high | 15.57 | 11.21 | 15.52 | 1.01× | 0.72× | 22/40 | 0/40 |
| mix-long | 16.55 | 15.94 | 15.97 | 1.01× | 0.96× | 23/40 | 17/40 |
| mix-dense | 10.59 | 5.48 | 10.44 | 1.01× | 0.52× | 23/40 | 0/40 |
| distinct-hot | 9.59 | 18.48 | 9.47 | 0.99× | 1.93× | 20/40 | 40/40 |
| distinct-sparse | 6.17 | 7.36 | 6.36 | 1.02× | 1.14× | 24/40 | 31/40 |
| distinct-wide | 12.23 | 21.61 | 13.67 | 0.92× | 1.81× | 17/40 | 39/40 |
| pairs-shuffled | 21.51 | 29.35 | 21.71 | 1.00× | 1.34× | 19/40 | 38/40 |

[cross47-a](cross47-a.csv) · [cross47-b](cross47-b.csv)

