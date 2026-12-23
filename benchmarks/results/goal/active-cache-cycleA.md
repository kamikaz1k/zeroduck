### active-cache versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 310.50 | 580.75 | 308.58 | 1.04× | 1.97× | 11/20 | 18/20 |
| report-Q11-100 | 60.40 | 148.98 | 64.74 | 0.96× | 2.29× | 7/20 | 20/20 |
| report-Q14-100 | 487.36 | 1069.45 | 518.88 | 0.91× | 2.22× | 5/20 | 19/20 |
| report-Q9-8 | 32.69 | 42.97 | 29.46 | 1.06× | 1.36× | 12/20 | 20/20 |
| report-Q11-8 | 10.51 | 15.19 | 11.00 | 0.98× | 1.36× | 9/20 | 18/20 |
| report-Q14-8 | 54.38 | 98.96 | 53.80 | 1.03× | 1.62× | 10/20 | 19/20 |
| pairs-runs | 8.27 | 19.07 | 8.32 | 0.98× | 2.33× | 9/20 | 20/20 |
| pairs-shuffled | 26.93 | 34.31 | 22.24 | 1.14× | 1.57× | 16/20 | 17/20 |
| pairs-taxi | 208.04 | 114.17 | 95.31 | 2.20× | 1.16× | 19/20 | 15/20 |
| pairs-quantity | 674.66 | 706.72 | 651.96 | 1.02× | 1.02× | 10/20 | 10/20 |
| pairs-regions | 23.89 | 19.74 | 20.36 | 1.21× | 0.97× | 18/20 | 7/20 |
| pairs-engine | 27.16 | 45.50 | 22.73 | 1.20× | 1.94× | 17/20 | 20/20 |
| pairs-counter | 19.88 | 42.15 | 21.49 | 1.01× | 2.11× | 10/20 | 19/20 |
| pairs-refresh | 28.19 | 38.10 | 23.07 | 1.22× | 1.66× | 19/20 | 20/20 |
| distinct-wide | 11.27 | 24.90 | 12.45 | 0.98× | 1.93× | 6/20 | 20/20 |
| distinct-sparse | 8.37 | 8.79 | 8.30 | 0.95× | 0.97× | 8/20 | 9/20 |
| distinct-hot | 11.48 | 24.41 | 11.40 | 0.98× | 2.05× | 9/20 | 20/20 |
| users8 | 9.73 | 25.87 | 10.00 | 0.98× | 2.58× | 7/20 | 20/20 |
| distinct-one | 24.27 | 29.07 | 23.80 | 0.99× | 1.21× | 8/20 | 20/20 |
| report-Q15-8 | 55.87 | 75.06 | 59.32 | 1.00× | 1.29× | 10/20 | 18/20 |
| degree-single | 18.20 | 18.71 | 18.08 | 0.97× | 1.06× | 8/20 | 14/20 |
| degree-common | 14.02 | 19.01 | 14.50 | 1.04× | 1.41× | 11/20 | 20/20 |
| degree-unique | 23.10 | 28.40 | 22.47 | 1.01× | 1.23× | 10/20 | 19/20 |

[cycle48-a](cycle48-a.csv)

