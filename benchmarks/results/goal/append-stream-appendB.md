### append-stream versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-8 | 48.56 | 61.36 | 48.88 | 0.99× | 1.20× | 8/20 | 19/20 |
| distinct-one | 23.25 | 27.87 | 23.71 | 0.98× | 1.21× | 8/20 | 20/20 |
| users8 | 9.58 | 23.23 | 9.48 | 1.06× | 2.53× | 14/20 | 20/20 |
| distinct-hot | 8.96 | 17.68 | 8.73 | 1.04× | 2.00× | 13/20 | 20/20 |
| distinct-sparse | 5.70 | 6.37 | 5.61 | 0.99× | 1.10× | 10/20 | 16/20 |
| distinct-wide | 10.41 | 19.56 | 10.43 | 0.99× | 1.84× | 10/20 | 20/20 |
| pairs-refresh | 27.15 | 36.81 | 26.44 | 1.01× | 1.38× | 10/20 | 18/20 |
| pairs-counter | 16.81 | 32.20 | 16.10 | 1.01× | 1.93× | 12/20 | 20/20 |
| pairs-engine | 20.85 | 36.61 | 21.49 | 1.01× | 1.74× | 13/20 | 20/20 |
| pairs-regions | 21.92 | 18.24 | 22.32 | 1.01× | 0.78× | 11/20 | 0/20 |
| pairs-quantity | 587.37 | 694.76 | 641.87 | 0.91× | 0.93× | 6/20 | 7/20 |
| pairs-taxi | 164.68 | 98.93 | 175.04 | 0.98× | 0.56× | 8/20 | 0/20 |
| pairs-shuffled | 21.26 | 29.01 | 20.87 | 1.00× | 1.37× | 9/20 | 19/20 |
| pairs-runs | 7.54 | 17.85 | 7.52 | 1.00× | 2.13× | 10/20 | 20/20 |
| report-Q14-8 | 46.11 | 84.72 | 47.38 | 0.98× | 1.73× | 8/20 | 20/20 |
| report-Q11-8 | 9.14 | 13.07 | 8.97 | 1.02× | 1.41× | 12/20 | 20/20 |
| report-Q9-8 | 25.59 | 32.80 | 25.53 | 0.99× | 1.27× | 10/20 | 20/20 |
| report-Q14-100 | 400.55 | 946.35 | 385.05 | 1.03× | 2.35× | 12/20 | 19/20 |
| report-Q11-100 | 50.39 | 113.52 | 50.19 | 1.00× | 2.27× | 10/20 | 20/20 |
| report-Q9-100 | 222.30 | 447.37 | 216.58 | 1.01× | 2.02× | 11/20 | 20/20 |

[append48-b](append48-b.csv)

