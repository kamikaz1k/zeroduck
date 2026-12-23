### append-ahead versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-8 | 48.56 | 61.36 | 48.30 | 1.01× | 1.26× | 11/20 | 19/20 |
| distinct-one | 23.25 | 27.87 | 22.89 | 1.02× | 1.22× | 11/20 | 19/20 |
| users8 | 9.58 | 23.23 | 9.54 | 1.01× | 2.45× | 10/20 | 20/20 |
| distinct-hot | 8.96 | 17.68 | 8.84 | 1.02× | 1.98× | 14/20 | 20/20 |
| distinct-sparse | 5.70 | 6.37 | 5.70 | 1.02× | 1.12× | 13/20 | 20/20 |
| distinct-wide | 10.41 | 19.56 | 9.98 | 1.02× | 1.85× | 13/20 | 18/20 |
| pairs-refresh | 27.15 | 36.81 | 26.27 | 1.02× | 1.40× | 12/20 | 19/20 |
| pairs-counter | 16.81 | 32.20 | 16.99 | 0.99× | 1.89× | 8/20 | 20/20 |
| pairs-engine | 20.85 | 36.61 | 20.63 | 1.00× | 1.75× | 10/20 | 20/20 |
| pairs-regions | 21.92 | 18.24 | 21.98 | 1.00× | 0.80× | 11/20 | 2/20 |
| pairs-quantity | 587.37 | 694.76 | 701.20 | 0.93× | 0.99× | 6/20 | 9/20 |
| pairs-taxi | 164.68 | 98.93 | 174.82 | 1.00× | 0.59× | 9/20 | 0/20 |
| pairs-shuffled | 21.26 | 29.01 | 21.62 | 0.98× | 1.32× | 9/20 | 18/20 |
| pairs-runs | 7.54 | 17.85 | 7.99 | 1.00× | 2.24× | 10/20 | 20/20 |
| report-Q14-8 | 46.11 | 84.72 | 46.18 | 1.01× | 1.72× | 11/20 | 20/20 |
| report-Q11-8 | 9.14 | 13.07 | 9.00 | 1.03× | 1.39× | 12/20 | 19/20 |
| report-Q9-8 | 25.59 | 32.80 | 25.57 | 1.00× | 1.24× | 7/20 | 19/20 |
| report-Q14-100 | 400.55 | 946.35 | 410.70 | 0.98× | 2.32× | 9/20 | 20/20 |
| report-Q11-100 | 50.39 | 113.52 | 49.89 | 0.98× | 2.25× | 8/20 | 20/20 |
| report-Q9-100 | 222.30 | 447.37 | 237.76 | 1.00× | 1.76× | 10/20 | 20/20 |

[append48-b](append48-b.csv)

