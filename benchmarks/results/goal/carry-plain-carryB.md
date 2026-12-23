### carry-plain versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-8 | 48.33 | 57.69 | 47.82 | 1.02× | 1.21× | 9/12 | 12/12 |
| distinct-one | 23.00 | 27.43 | 24.10 | 0.95× | 1.18× | 2/12 | 11/12 |
| users8 | 10.17 | 24.70 | 9.82 | 1.07× | 2.49× | 10/12 | 12/12 |
| distinct-hot | 8.84 | 17.33 | 9.05 | 0.98× | 1.94× | 5/12 | 12/12 |
| distinct-sparse | 5.77 | 6.05 | 5.42 | 1.05× | 1.09× | 10/12 | 9/12 |
| distinct-wide | 9.04 | 17.85 | 8.53 | 1.04× | 2.01× | 7/12 | 12/12 |
| pairs-refresh | 24.97 | 34.07 | 26.00 | 0.99× | 1.32× | 6/12 | 12/12 |
| pairs-counter | 17.70 | 34.89 | 18.19 | 0.98× | 1.95× | 5/12 | 12/12 |
| pairs-engine | 22.19 | 40.09 | 23.71 | 0.96× | 1.78× | 4/12 | 11/12 |
| pairs-regions | 22.73 | 18.38 | 22.93 | 0.99× | 0.80× | 5/12 | 0/12 |
| pairs-quantity | 556.46 | 483.07 | 599.86 | 0.94× | 0.81× | 3/12 | 3/12 |
| pairs-taxi | 164.32 | 94.86 | 178.15 | 0.96× | 0.55× | 4/12 | 1/12 |
| pairs-shuffled | 21.26 | 28.17 | 21.61 | 0.97× | 1.31× | 3/12 | 12/12 |
| pairs-runs | 7.25 | 15.58 | 7.19 | 1.01× | 2.18× | 8/12 | 12/12 |
| report-Q14-8 | 45.05 | 77.85 | 47.83 | 0.97× | 1.63× | 1/12 | 12/12 |
| report-Q11-8 | 8.96 | 12.99 | 9.43 | 0.97× | 1.38× | 4/12 | 12/12 |
| report-Q9-8 | 25.82 | 32.95 | 25.90 | 0.99× | 1.27× | 5/12 | 12/12 |
| report-Q14-100 | 381.01 | 900.85 | 400.23 | 0.98× | 2.29× | 6/12 | 12/12 |
| report-Q11-100 | 48.74 | 111.96 | 49.01 | 1.00× | 2.30× | 6/12 | 12/12 |
| report-Q9-100 | 205.32 | 384.69 | 213.30 | 0.96× | 1.82× | 1/12 | 12/12 |

[carry48-b](carry48-b.csv)

