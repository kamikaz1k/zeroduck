### slots-four versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 383.15 | 605.16 | 377.58 | 1.02× | 1.57× | 23/40 | 39/40 |
| report-Q14-100 | 399.96 | 877.45 | 412.99 | 1.00× | 2.07× | 20/40 | 40/40 |
| report-Q9-100 | 214.25 | 426.57 | 219.39 | 0.98× | 1.89× | 18/40 | 39/40 |
| report-Q15-8 | 48.24 | 58.90 | 45.78 | 1.07× | 1.28× | 35/40 | 39/40 |
| report-Q14-8 | 46.03 | 77.00 | 47.01 | 0.99× | 1.63× | 18/40 | 39/40 |
| report-Q9-8 | 26.24 | 34.56 | 26.34 | 1.01× | 1.28× | 22/40 | 40/40 |
| mix-high | 17.35 | 12.23 | 13.32 | 1.31× | 0.87× | 36/40 | 9/40 |
| mix-dense | 11.38 | 6.07 | 10.44 | 1.06× | 0.57× | 30/40 | 0/40 |
| mix-low | 16.63 | 11.87 | 13.05 | 1.25× | 0.85× | 38/40 | 8/40 |
| mix-long | 16.80 | 15.97 | 13.64 | 1.26× | 1.22× | 35/40 | 32/40 |
| mix-many | 17.77 | 12.23 | 14.54 | 1.24× | 0.79× | 35/40 | 2/40 |
| mix-both | 15.96 | 10.46 | 12.89 | 1.21× | 0.79× | 35/40 | 4/40 |
| composite-one | 19.10 | 19.06 | 19.68 | 0.99× | 0.96× | 18/40 | 15/40 |
| composite-sparse | 5.31 | 6.15 | 5.28 | 1.01× | 1.15× | 21/40 | 35/40 |
| composite-wide | 26.80 | 18.51 | 23.04 | 1.17× | 0.81× | 34/40 | 1/40 |
| composite-hot | 7.53 | 9.05 | 7.33 | 1.01× | 1.23× | 21/40 | 37/40 |
| distinct-sparse | 6.83 | 7.80 | 6.82 | 0.97× | 1.15× | 18/40 | 33/40 |
| distinct-hot | 9.69 | 19.90 | 9.73 | 1.00× | 2.04× | 19/40 | 40/40 |
| distinct-wide | 9.44 | 19.05 | 11.34 | 0.88× | 1.73× | 12/40 | 40/40 |
| pairs-taxi | 197.88 | 110.55 | 188.89 | 1.04× | 0.57× | 22/40 | 1/40 |
| pairs-runs | 7.59 | 16.51 | 7.50 | 1.02× | 2.17× | 24/40 | 40/40 |
| pairs-shuffled | 22.44 | 31.47 | 22.46 | 0.99× | 1.37× | 16/40 | 38/40 |

[slots48-a](slots48-a.csv) · [slots48-b](slots48-b.csv)

