### span-adaptive versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 225.87 | 482.82 | 246.75 | 0.94× | 1.90× | 8/24 | 24/24 |
| report-Q9-8 | 25.69 | 33.37 | 25.94 | 0.98× | 1.27× | 9/24 | 23/24 |
| report-Q11-8 | 10.05 | 13.97 | 9.77 | 1.01× | 1.46× | 13/24 | 23/24 |
| report-Q14-8 | 51.92 | 80.37 | 50.39 | 1.00× | 1.58× | 13/24 | 24/24 |
| pairs-shuffled | 21.94 | 30.37 | 21.31 | 1.03× | 1.42× | 16/24 | 24/24 |
| pairs-runs | 7.65 | 16.72 | 7.66 | 1.00× | 2.17× | 12/24 | 24/24 |
| pairs-refresh | 27.63 | 38.68 | 22.92 | 1.24× | 1.77× | 23/24 | 24/24 |
| pairs-quantity | 646.16 | 636.37 | 677.18 | 0.94× | 0.93× | 9/24 | 11/24 |
| pairs-engine | 21.64 | 38.62 | 22.13 | 1.02× | 1.87× | 14/24 | 24/24 |
| pairs-regions | 21.94 | 17.57 | 18.61 | 1.16× | 0.94× | 23/24 | 4/24 |
| pairs-taxi | 183.42 | 106.33 | 94.29 | 1.96× | 1.22× | 23/24 | 20/24 |
| pairs-counter | 16.39 | 33.80 | 16.33 | 0.97× | 1.97× | 9/24 | 24/24 |
| distinct-hot | 9.36 | 17.48 | 9.43 | 1.01× | 1.90× | 14/24 | 24/24 |
| distinct-sparse | 5.88 | 6.53 | 5.87 | 1.00× | 1.09× | 13/24 | 22/24 |
| distinct-wide | 10.29 | 18.03 | 11.25 | 0.94× | 1.66× | 7/24 | 23/24 |
| distinct-one | 23.90 | 29.02 | 24.44 | 0.95× | 1.22× | 7/24 | 21/24 |

[stream46-a](stream46-a.csv) · [stream46-b](stream46-b.csv)

