### page-offsets versus page-order and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | page-order | DuckDB | Candidate | vs page-order | vs DuckDB | Wins vs page-order | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 481.09 | 784.95 | 420.66 | 1.16× | 1.80× | 32/40 | 39/40 |
| report-Q14-100 | 498.88 | 1117.68 | 523.50 | 0.95× | 2.11× | 17/40 | 39/40 |
| report-Q11-100 | 59.56 | 129.09 | 60.55 | 0.98× | 2.10× | 15/40 | 40/40 |
| report-Q9-100 | 232.63 | 470.64 | 233.77 | 0.97× | 2.00× | 18/40 | 40/40 |
| Q6 distinct phrases | 269.46 | 484.12 | 262.65 | 0.98× | 1.72× | 18/40 | 36/40 |
| Q13 phrase ranking | 308.21 | 560.11 | 299.55 | 1.01× | 1.79× | 21/40 | 36/40 |
| report-Q9-8 | 27.99 | 35.96 | 28.80 | 1.00× | 1.23× | 18/40 | 36/40 |
| report-Q11-8 | 9.73 | 13.57 | 10.12 | 0.95× | 1.33× | 17/40 | 37/40 |
| report-Q14-8 | 52.22 | 84.49 | 52.12 | 0.99× | 1.60× | 16/40 | 37/40 |
| report-Q15-8 | 52.74 | 59.78 | 49.01 | 1.08× | 1.19× | 32/40 | 37/40 |
| composite-hot | 5.97 | 7.54 | 5.92 | 1.02× | 1.22× | 21/40 | 40/40 |
| composite-wide | 25.15 | 18.29 | 25.18 | 0.99× | 0.72× | 18/40 | 2/40 |
| mix-low | 15.88 | 11.36 | 15.80 | 1.01× | 0.67× | 24/40 | 2/40 |
| mix-high | 15.57 | 11.21 | 15.83 | 0.97× | 0.68× | 17/40 | 0/40 |
| mix-long | 16.55 | 15.94 | 16.27 | 1.02× | 0.97× | 23/40 | 15/40 |
| mix-dense | 10.59 | 5.48 | 10.57 | 0.99× | 0.51× | 19/40 | 1/40 |
| distinct-hot | 9.59 | 18.48 | 9.39 | 1.01× | 1.96× | 26/40 | 40/40 |
| distinct-sparse | 6.17 | 7.36 | 6.18 | 1.01× | 1.15× | 21/40 | 30/40 |
| distinct-wide | 12.23 | 21.61 | 12.31 | 0.99× | 1.84× | 19/40 | 40/40 |
| pairs-shuffled | 21.51 | 29.35 | 22.33 | 0.98× | 1.34× | 18/40 | 38/40 |

[cross47-a](cross47-a.csv) · [cross47-b](cross47-b.csv)

