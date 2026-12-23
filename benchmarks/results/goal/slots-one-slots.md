### slots-one versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 383.15 | 605.16 | 391.68 | 1.00× | 1.62× | 20/40 | 40/40 |
| report-Q14-100 | 399.96 | 877.45 | 400.30 | 0.99× | 2.15× | 19/40 | 39/40 |
| report-Q9-100 | 214.25 | 426.57 | 214.03 | 0.99× | 1.96× | 20/40 | 39/40 |
| report-Q15-8 | 48.24 | 58.90 | 44.59 | 1.08× | 1.33× | 37/40 | 38/40 |
| report-Q14-8 | 46.03 | 77.00 | 45.80 | 1.01× | 1.66× | 23/40 | 39/40 |
| report-Q9-8 | 26.24 | 34.56 | 26.79 | 0.98× | 1.26× | 17/40 | 35/40 |
| mix-high | 17.35 | 12.23 | 20.06 | 0.90× | 0.58× | 10/40 | 0/40 |
| mix-dense | 11.38 | 6.07 | 8.41 | 1.36× | 0.72× | 36/40 | 1/40 |
| mix-low | 16.63 | 11.87 | 19.08 | 0.84× | 0.57× | 6/40 | 1/40 |
| mix-long | 16.80 | 15.97 | 20.16 | 0.86× | 0.82× | 4/40 | 3/40 |
| mix-many | 17.77 | 12.23 | 16.62 | 1.11× | 0.72× | 34/40 | 3/40 |
| mix-both | 15.96 | 10.46 | 18.52 | 0.89× | 0.56× | 7/40 | 2/40 |
| composite-one | 19.10 | 19.06 | 19.55 | 0.99× | 0.99× | 17/40 | 18/40 |
| composite-sparse | 5.31 | 6.15 | 5.37 | 0.99× | 1.13× | 18/40 | 35/40 |
| composite-wide | 26.80 | 18.51 | 48.55 | 0.55× | 0.38× | 0/40 | 0/40 |
| composite-hot | 7.53 | 9.05 | 7.52 | 1.02× | 1.26× | 22/40 | 35/40 |
| distinct-sparse | 6.83 | 7.80 | 6.98 | 0.96× | 1.07× | 19/40 | 29/40 |
| distinct-hot | 9.69 | 19.90 | 9.50 | 1.02× | 2.05× | 23/40 | 40/40 |
| distinct-wide | 9.44 | 19.05 | 10.78 | 0.99× | 1.87× | 18/40 | 40/40 |
| pairs-taxi | 197.88 | 110.55 | 190.91 | 1.04× | 0.58× | 23/40 | 2/40 |
| pairs-runs | 7.59 | 16.51 | 7.55 | 0.99× | 2.16× | 19/40 | 40/40 |
| pairs-shuffled | 22.44 | 31.47 | 22.43 | 1.01× | 1.39× | 21/40 | 39/40 |

[slots48-a](slots48-a.csv) · [slots48-b](slots48-b.csv)

