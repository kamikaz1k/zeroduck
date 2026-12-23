### cycle-probe versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 310.50 | 580.75 | 295.69 | 0.93× | 1.92× | 8/20 | 18/20 |
| report-Q11-100 | 60.40 | 148.98 | 66.79 | 0.97× | 2.32× | 8/20 | 20/20 |
| report-Q14-100 | 487.36 | 1069.45 | 526.67 | 0.93× | 2.11× | 7/20 | 19/20 |
| report-Q9-8 | 32.69 | 42.97 | 32.59 | 1.02× | 1.31× | 13/20 | 20/20 |
| report-Q11-8 | 10.51 | 15.19 | 10.75 | 0.98× | 1.37× | 9/20 | 19/20 |
| report-Q14-8 | 54.38 | 98.96 | 54.46 | 1.07× | 1.77× | 12/20 | 20/20 |
| pairs-runs | 8.27 | 19.07 | 8.16 | 1.00× | 2.26× | 9/20 | 20/20 |
| pairs-shuffled | 26.93 | 34.31 | 23.28 | 1.06× | 1.45× | 15/20 | 17/20 |
| pairs-taxi | 208.04 | 114.17 | 94.18 | 2.19× | 1.16× | 20/20 | 17/20 |
| pairs-quantity | 674.66 | 706.72 | 738.66 | 0.96× | 0.99× | 9/20 | 10/20 |
| pairs-regions | 23.89 | 19.74 | 19.80 | 1.22× | 1.00× | 18/20 | 10/20 |
| pairs-engine | 27.16 | 45.50 | 22.82 | 1.14× | 1.87× | 12/20 | 20/20 |
| pairs-counter | 19.88 | 42.15 | 20.09 | 0.97× | 2.12× | 9/20 | 19/20 |
| pairs-refresh | 28.19 | 38.10 | 22.75 | 1.25× | 1.65× | 19/20 | 19/20 |
| distinct-wide | 11.27 | 24.90 | 12.05 | 0.96× | 2.06× | 8/20 | 20/20 |
| distinct-sparse | 8.37 | 8.79 | 8.09 | 0.96× | 1.17× | 9/20 | 13/20 |
| distinct-hot | 11.48 | 24.41 | 11.45 | 1.01× | 1.95× | 12/20 | 19/20 |
| users8 | 9.73 | 25.87 | 9.79 | 0.98× | 2.58× | 9/20 | 20/20 |
| distinct-one | 24.27 | 29.07 | 23.55 | 1.04× | 1.25× | 15/20 | 19/20 |
| report-Q15-8 | 55.87 | 75.06 | 54.61 | 1.01× | 1.38× | 11/20 | 19/20 |
| degree-single | 18.20 | 18.71 | 18.66 | 0.92× | 0.99× | 8/20 | 7/20 |
| degree-common | 14.02 | 19.01 | 13.24 | 1.03× | 1.39× | 12/20 | 20/20 |
| degree-unique | 23.10 | 28.40 | 23.32 | 1.01× | 1.27× | 11/20 | 19/20 |

[cycle48-a](cycle48-a.csv)

