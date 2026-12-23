### span-recent versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 225.87 | 482.82 | 233.27 | 0.96× | 1.92× | 10/24 | 24/24 |
| report-Q9-8 | 25.69 | 33.37 | 25.82 | 0.98× | 1.29× | 9/24 | 23/24 |
| report-Q11-8 | 10.05 | 13.97 | 10.10 | 1.01× | 1.38× | 12/24 | 23/24 |
| report-Q14-8 | 51.92 | 80.37 | 49.62 | 1.00× | 1.60× | 11/24 | 23/24 |
| pairs-shuffled | 21.94 | 30.37 | 20.94 | 1.07× | 1.43× | 21/24 | 24/24 |
| pairs-runs | 7.65 | 16.72 | 7.61 | 1.01× | 2.21× | 14/24 | 24/24 |
| pairs-refresh | 27.63 | 38.68 | 22.40 | 1.22× | 1.75× | 21/24 | 23/24 |
| pairs-quantity | 646.16 | 636.37 | 709.17 | 0.93× | 0.92× | 6/24 | 9/24 |
| pairs-engine | 21.64 | 38.62 | 20.57 | 1.05× | 1.82× | 16/24 | 22/24 |
| pairs-regions | 21.94 | 17.57 | 19.13 | 1.16× | 0.93× | 21/24 | 6/24 |
| pairs-taxi | 183.42 | 106.33 | 82.97 | 2.09× | 1.20× | 24/24 | 22/24 |
| pairs-counter | 16.39 | 33.80 | 16.41 | 0.99× | 1.98× | 7/24 | 24/24 |
| distinct-hot | 9.36 | 17.48 | 9.52 | 0.99× | 1.85× | 10/24 | 24/24 |
| distinct-sparse | 5.88 | 6.53 | 6.03 | 0.98× | 1.09× | 11/24 | 19/24 |
| distinct-wide | 10.29 | 18.03 | 11.94 | 0.95× | 1.72× | 9/24 | 24/24 |
| distinct-one | 23.90 | 29.02 | 24.89 | 0.98× | 1.20× | 10/24 | 20/24 |

[stream46-a](stream46-a.csv) · [stream46-b](stream46-b.csv)

