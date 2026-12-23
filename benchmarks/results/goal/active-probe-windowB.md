### active-probe versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| degree-unique | 23.00 | 32.60 | 23.85 | 0.96× | 1.33× | 7/20 | 17/20 |
| degree-common | 13.30 | 19.11 | 13.94 | 0.95× | 1.46× | 8/20 | 20/20 |
| degree-single | 19.42 | 20.54 | 18.58 | 1.06× | 1.11× | 13/20 | 18/20 |
| report-Q15-8 | 51.96 | 69.05 | 56.50 | 1.01× | 1.33× | 11/20 | 18/20 |
| distinct-one | 23.91 | 32.07 | 24.01 | 0.99× | 1.26× | 10/20 | 16/20 |
| users8 | 11.98 | 35.08 | 12.37 | 0.96× | 2.80× | 9/20 | 19/20 |
| distinct-hot | 10.70 | 24.28 | 10.19 | 1.05× | 2.04× | 13/20 | 18/20 |
| distinct-sparse | 6.80 | 7.19 | 6.63 | 1.05× | 1.12× | 11/20 | 15/20 |
| distinct-wide | 11.85 | 20.07 | 11.25 | 1.00× | 1.85× | 10/20 | 19/20 |
| pairs-refresh | 33.79 | 43.44 | 27.32 | 1.17× | 1.56× | 15/20 | 20/20 |
| pairs-counter | 17.31 | 34.14 | 17.02 | 1.02× | 2.00× | 13/20 | 20/20 |
| pairs-engine | 22.29 | 38.85 | 21.54 | 1.03× | 1.86× | 13/20 | 20/20 |
| pairs-regions | 23.38 | 20.23 | 20.02 | 1.15× | 0.96× | 17/20 | 9/20 |
| pairs-quantity | 727.82 | 726.83 | 711.88 | 1.00× | 1.01× | 10/20 | 10/20 |
| pairs-taxi | 230.57 | 118.86 | 109.76 | 1.92× | 1.09× | 19/20 | 13/20 |
| pairs-shuffled | 23.81 | 31.99 | 23.28 | 1.02× | 1.33× | 11/20 | 20/20 |
| pairs-runs | 8.23 | 18.00 | 8.80 | 0.95× | 2.14× | 6/20 | 20/20 |
| report-Q14-8 | 46.91 | 87.59 | 52.59 | 0.95× | 1.75× | 7/20 | 19/20 |
| report-Q11-8 | 10.10 | 13.99 | 10.23 | 0.98× | 1.37× | 7/20 | 20/20 |
| report-Q9-8 | 28.18 | 36.67 | 28.55 | 1.02× | 1.34× | 12/20 | 19/20 |
| report-Q14-100 | 457.30 | 1167.95 | 449.27 | 1.04× | 2.46× | 11/20 | 20/20 |
| report-Q11-100 | 57.77 | 161.21 | 60.98 | 0.92× | 2.49× | 8/20 | 20/20 |
| report-Q9-100 | 307.24 | 567.90 | 294.66 | 1.08× | 1.82× | 11/20 | 17/20 |

[window48-b](window48-b.csv)

