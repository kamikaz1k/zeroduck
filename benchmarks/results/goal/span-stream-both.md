### span-stream versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 225.87 | 482.82 | 230.53 | 0.99× | 2.00× | 12/24 | 24/24 |
| report-Q9-8 | 25.69 | 33.37 | 25.26 | 1.01× | 1.30× | 13/24 | 24/24 |
| report-Q11-8 | 10.05 | 13.97 | 9.83 | 1.03× | 1.48× | 17/24 | 23/24 |
| report-Q14-8 | 51.92 | 80.37 | 51.50 | 1.01× | 1.55× | 14/24 | 23/24 |
| pairs-shuffled | 21.94 | 30.37 | 21.78 | 1.01× | 1.36× | 12/24 | 22/24 |
| pairs-runs | 7.65 | 16.72 | 7.53 | 1.02× | 2.22× | 16/24 | 24/24 |
| pairs-refresh | 27.63 | 38.68 | 27.21 | 1.00× | 1.44× | 12/24 | 24/24 |
| pairs-quantity | 646.16 | 636.37 | 642.21 | 0.99× | 1.04× | 12/24 | 14/24 |
| pairs-engine | 21.64 | 38.62 | 21.41 | 1.00× | 1.76× | 14/24 | 23/24 |
| pairs-regions | 21.94 | 17.57 | 21.56 | 0.99× | 0.79× | 10/24 | 0/24 |
| pairs-taxi | 183.42 | 106.33 | 188.97 | 0.98× | 0.56× | 10/24 | 0/24 |
| pairs-counter | 16.39 | 33.80 | 16.22 | 1.01× | 2.08× | 13/24 | 24/24 |
| distinct-hot | 9.36 | 17.48 | 9.16 | 1.02× | 1.89× | 18/24 | 24/24 |
| distinct-sparse | 5.88 | 6.53 | 5.97 | 0.99× | 1.08× | 11/24 | 18/24 |
| distinct-wide | 10.29 | 18.03 | 10.66 | 0.97× | 1.71× | 11/24 | 22/24 |
| distinct-one | 23.90 | 29.02 | 23.98 | 1.00× | 1.24× | 11/24 | 23/24 |

[stream46-a](stream46-a.csv) · [stream46-b](stream46-b.csv)

