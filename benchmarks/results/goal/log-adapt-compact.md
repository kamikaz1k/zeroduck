### log-adapt versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 261.76 | 466.28 | 258.24 | 0.99× | 1.73× | 10/20 | 20/20 |
| report-Q9-8 | 29.72 | 34.68 | 30.05 | 0.99× | 1.13× | 9/20 | 17/20 |
| report-Q11-8 | 10.16 | 14.49 | 10.61 | 0.98× | 1.30× | 8/20 | 18/20 |
| report-Q14-8 | 53.58 | 82.06 | 54.80 | 1.01× | 1.49× | 11/20 | 20/20 |
| pairs-runs | 8.02 | 16.81 | 8.01 | 1.01× | 2.12× | 11/20 | 20/20 |
| pairs-shuffled | 22.01 | 31.21 | 22.94 | 0.97× | 1.34× | 7/20 | 17/20 |
| pairs-taxi | 188.05 | 101.63 | 128.19 | 1.47× | 0.77× | 19/20 | 1/20 |
| pairs-regions | 23.78 | 18.33 | 21.12 | 1.15× | 0.87× | 19/20 | 0/20 |
| pairs-refresh | 28.76 | 37.64 | 24.54 | 1.15× | 1.49× | 17/20 | 17/20 |
| pairs-counter | 18.88 | 32.14 | 19.29 | 0.98× | 1.69× | 7/20 | 20/20 |
| pairs-engine | 23.88 | 37.42 | 22.95 | 1.03× | 1.61× | 16/20 | 20/20 |
| distinct-hot | 10.16 | 19.22 | 10.15 | 1.00× | 1.89× | 10/20 | 20/20 |
| distinct-one | 25.13 | 29.87 | 25.23 | 1.02× | 1.18× | 13/20 | 19/20 |
| distinct-wide | 15.78 | 18.71 | 15.18 | 0.96× | 1.21× | 8/20 | 18/20 |
| distinct-sparse | 7.24 | 7.33 | 7.60 | 0.95× | 0.98× | 8/20 | 7/20 |

[dense46a](dense46a.csv) · [dense46b](dense46b.csv)

