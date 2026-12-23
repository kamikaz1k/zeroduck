### active-cache versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| degree-unique | 23.00 | 32.60 | 24.05 | 0.97× | 1.32× | 7/20 | 18/20 |
| degree-common | 13.30 | 19.11 | 12.82 | 1.00× | 1.48× | 11/20 | 19/20 |
| degree-single | 19.42 | 20.54 | 18.44 | 1.00× | 1.07× | 11/20 | 17/20 |
| report-Q15-8 | 51.96 | 69.05 | 50.62 | 1.00× | 1.33× | 10/20 | 16/20 |
| distinct-one | 23.91 | 32.07 | 24.76 | 0.99× | 1.25× | 10/20 | 18/20 |
| users8 | 11.98 | 35.08 | 12.07 | 0.99× | 2.63× | 8/20 | 20/20 |
| distinct-hot | 10.70 | 24.28 | 10.36 | 1.07× | 2.16× | 12/20 | 17/20 |
| distinct-sparse | 6.80 | 7.19 | 6.67 | 1.05× | 1.09× | 13/20 | 14/20 |
| distinct-wide | 11.85 | 20.07 | 12.04 | 0.99× | 1.68× | 10/20 | 20/20 |
| pairs-refresh | 33.79 | 43.44 | 31.17 | 1.23× | 1.69× | 16/20 | 17/20 |
| pairs-counter | 17.31 | 34.14 | 16.66 | 1.03× | 2.07× | 14/20 | 20/20 |
| pairs-engine | 22.29 | 38.85 | 20.67 | 1.08× | 1.86× | 13/20 | 20/20 |
| pairs-regions | 23.38 | 20.23 | 19.79 | 1.18× | 1.00× | 17/20 | 9/20 |
| pairs-quantity | 727.82 | 726.83 | 693.50 | 0.97× | 1.01× | 9/20 | 10/20 |
| pairs-taxi | 230.57 | 118.86 | 111.81 | 1.94× | 1.10× | 20/20 | 11/20 |
| pairs-shuffled | 23.81 | 31.99 | 21.51 | 1.10× | 1.50× | 18/20 | 19/20 |
| pairs-runs | 8.23 | 18.00 | 8.33 | 0.95× | 2.17× | 8/20 | 20/20 |
| report-Q14-8 | 46.91 | 87.59 | 48.78 | 1.01× | 1.75× | 12/20 | 19/20 |
| report-Q11-8 | 10.10 | 13.99 | 9.92 | 1.00× | 1.37× | 10/20 | 20/20 |
| report-Q9-8 | 28.18 | 36.67 | 28.43 | 1.01× | 1.29× | 11/20 | 17/20 |
| report-Q14-100 | 457.30 | 1167.95 | 463.42 | 0.97× | 2.29× | 8/20 | 20/20 |
| report-Q11-100 | 57.77 | 161.21 | 62.96 | 0.95× | 2.47× | 7/20 | 20/20 |
| report-Q9-100 | 307.24 | 567.90 | 273.56 | 1.07× | 2.15× | 14/20 | 19/20 |

[window48-b](window48-b.csv)

