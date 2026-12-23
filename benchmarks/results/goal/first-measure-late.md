### first-measure versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 429.08 | 1268.53 | 461.11 | 0.97× | 2.20× | 14/40 | 38/40 |
| report-Q11-100 | 51.90 | 118.06 | 52.72 | 0.99× | 2.24× | 18/40 | 38/40 |
| report-Q9-100 | 239.08 | 441.42 | 230.25 | 1.01× | 1.91× | 24/40 | 40/40 |
| report-Q14-8 | 46.76 | 79.86 | 46.43 | 1.03× | 1.74× | 25/40 | 39/40 |
| report-Q11-8 | 9.25 | 13.30 | 9.35 | 0.97× | 1.40× | 16/40 | 37/40 |
| report-Q9-8 | 26.25 | 34.60 | 26.32 | 1.00× | 1.30× | 17/40 | 36/40 |
| degree-single | 18.40 | 17.69 | 15.29 | 1.20× | 1.17× | 40/40 | 37/40 |
| degree-paired | 20.21 | 23.79 | 20.42 | 1.01× | 1.16× | 22/40 | 28/40 |
| degree-unique | 23.17 | 28.26 | 23.31 | 1.01× | 1.22× | 21/40 | 37/40 |
| degree-common | 12.51 | 16.77 | 12.46 | 1.03× | 1.41× | 24/40 | 40/40 |
| distinct-one | 23.55 | 28.42 | 22.28 | 1.04× | 1.27× | 29/40 | 38/40 |
| distinct-sparse | 5.85 | 6.52 | 5.93 | 0.99× | 1.13× | 18/40 | 33/40 |
| distinct-hot | 9.40 | 18.89 | 9.51 | 0.99× | 1.95× | 19/40 | 40/40 |
| distinct-wide | 10.33 | 18.10 | 10.71 | 0.96× | 1.78× | 18/40 | 39/40 |
| pairs-taxi | 173.94 | 99.14 | 172.81 | 0.98× | 0.56× | 18/40 | 0/40 |
| pairs-shuffled | 23.68 | 32.32 | 24.28 | 0.99× | 1.32× | 13/40 | 36/40 |
| mix-high | 16.50 | 12.39 | 16.68 | 1.01× | 0.71× | 21/40 | 6/40 |
| mix-low | 16.47 | 11.52 | 16.41 | 0.98× | 0.72× | 18/40 | 3/40 |
| report-Q15-8 | 49.83 | 67.89 | 50.23 | 1.01× | 1.23× | 22/40 | 32/40 |
| Q37 URL ranking | 26.15 | 55.21 | 26.31 | 1.00× | 2.12× | 20/40 | 40/40 |

[late48-a](late48-a.csv) · [late48-b](late48-b.csv)

