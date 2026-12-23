### carry-hash versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-8 | 48.33 | 57.69 | 47.76 | 1.00× | 1.20× | 7/12 | 12/12 |
| distinct-one | 23.00 | 27.43 | 22.55 | 1.01× | 1.19× | 8/12 | 12/12 |
| users8 | 10.17 | 24.70 | 9.43 | 1.07× | 2.58× | 9/12 | 12/12 |
| distinct-hot | 8.84 | 17.33 | 8.82 | 1.02× | 1.99× | 7/12 | 12/12 |
| distinct-sparse | 5.77 | 6.05 | 5.83 | 1.01× | 1.03× | 7/12 | 9/12 |
| distinct-wide | 9.04 | 17.85 | 10.45 | 0.81× | 1.60× | 5/12 | 11/12 |
| pairs-refresh | 24.97 | 34.07 | 24.72 | 1.04× | 1.35× | 8/12 | 12/12 |
| pairs-counter | 17.70 | 34.89 | 17.24 | 0.99× | 2.02× | 5/12 | 12/12 |
| pairs-engine | 22.19 | 40.09 | 21.23 | 1.05× | 1.91× | 9/12 | 11/12 |
| pairs-regions | 22.73 | 18.38 | 23.52 | 0.99× | 0.79× | 6/12 | 1/12 |
| pairs-quantity | 556.46 | 483.07 | 560.45 | 0.96× | 0.86× | 3/12 | 2/12 |
| pairs-taxi | 164.32 | 94.86 | 170.96 | 0.97× | 0.55× | 3/12 | 0/12 |
| pairs-shuffled | 21.26 | 28.17 | 21.59 | 0.99× | 1.33× | 5/12 | 12/12 |
| pairs-runs | 7.25 | 15.58 | 7.31 | 0.99× | 2.16× | 5/12 | 12/12 |
| report-Q14-8 | 45.05 | 77.85 | 45.00 | 0.99× | 1.65× | 3/12 | 12/12 |
| report-Q11-8 | 8.96 | 12.99 | 9.29 | 0.96× | 1.39× | 5/12 | 12/12 |
| report-Q9-8 | 25.82 | 32.95 | 25.35 | 1.02× | 1.23× | 7/12 | 12/12 |
| report-Q14-100 | 381.01 | 900.85 | 425.52 | 0.94× | 2.04× | 3/12 | 12/12 |
| report-Q11-100 | 48.74 | 111.96 | 48.41 | 0.99× | 2.27× | 5/12 | 12/12 |
| report-Q9-100 | 205.32 | 384.69 | 206.81 | 0.99× | 1.84× | 3/12 | 12/12 |

[carry48-b](carry48-b.csv)

