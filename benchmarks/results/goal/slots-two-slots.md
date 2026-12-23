### slots-two versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 383.15 | 605.16 | 378.47 | 1.02× | 1.57× | 21/40 | 38/40 |
| report-Q14-100 | 399.96 | 877.45 | 407.53 | 1.00× | 2.20× | 19/40 | 40/40 |
| report-Q9-100 | 214.25 | 426.57 | 216.19 | 1.00× | 1.90× | 21/40 | 40/40 |
| report-Q15-8 | 48.24 | 58.90 | 44.85 | 1.08× | 1.31× | 38/40 | 40/40 |
| report-Q14-8 | 46.03 | 77.00 | 46.13 | 1.01× | 1.68× | 22/40 | 39/40 |
| report-Q9-8 | 26.24 | 34.56 | 26.49 | 1.00× | 1.27× | 18/40 | 39/40 |
| mix-high | 17.35 | 12.23 | 13.73 | 1.30× | 0.86× | 34/40 | 8/40 |
| mix-dense | 11.38 | 6.07 | 9.64 | 1.18× | 0.64× | 34/40 | 0/40 |
| mix-low | 16.63 | 11.87 | 13.19 | 1.24× | 0.90× | 38/40 | 6/40 |
| mix-long | 16.80 | 15.97 | 13.42 | 1.26× | 1.23× | 40/40 | 35/40 |
| mix-many | 17.77 | 12.23 | 13.68 | 1.38× | 0.89× | 38/40 | 10/40 |
| mix-both | 15.96 | 10.46 | 12.78 | 1.27× | 0.81× | 38/40 | 6/40 |
| composite-one | 19.10 | 19.06 | 19.42 | 0.98× | 0.96× | 16/40 | 16/40 |
| composite-sparse | 5.31 | 6.15 | 5.29 | 1.01× | 1.15× | 22/40 | 35/40 |
| composite-wide | 26.80 | 18.51 | 34.20 | 0.81× | 0.55× | 1/40 | 0/40 |
| composite-hot | 7.53 | 9.05 | 7.29 | 1.02× | 1.18× | 21/40 | 37/40 |
| distinct-sparse | 6.83 | 7.80 | 6.39 | 1.01× | 1.14× | 21/40 | 33/40 |
| distinct-hot | 9.69 | 19.90 | 9.52 | 1.01× | 2.07× | 22/40 | 40/40 |
| distinct-wide | 9.44 | 19.05 | 9.92 | 0.99× | 1.93× | 18/40 | 40/40 |
| pairs-taxi | 197.88 | 110.55 | 180.11 | 1.09× | 0.59× | 26/40 | 2/40 |
| pairs-runs | 7.59 | 16.51 | 7.48 | 1.00× | 2.17× | 21/40 | 40/40 |
| pairs-shuffled | 22.44 | 31.47 | 21.81 | 1.01× | 1.41× | 23/40 | 40/40 |

[slots48-a](slots48-a.csv) · [slots48-b](slots48-b.csv)

