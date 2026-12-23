### log-recent versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 261.76 | 466.28 | 276.77 | 0.98× | 1.70× | 9/20 | 20/20 |
| report-Q9-8 | 29.72 | 34.68 | 29.22 | 1.02× | 1.15× | 14/20 | 19/20 |
| report-Q11-8 | 10.16 | 14.49 | 10.50 | 0.96× | 1.30× | 8/20 | 18/20 |
| report-Q14-8 | 53.58 | 82.06 | 54.58 | 0.98× | 1.47× | 9/20 | 19/20 |
| pairs-runs | 8.02 | 16.81 | 8.38 | 0.99× | 2.06× | 5/20 | 20/20 |
| pairs-shuffled | 22.01 | 31.21 | 21.50 | 1.03× | 1.48× | 13/20 | 19/20 |
| pairs-taxi | 188.05 | 101.63 | 92.19 | 2.03× | 1.10× | 19/20 | 18/20 |
| pairs-regions | 23.78 | 18.33 | 21.29 | 1.12× | 0.86× | 19/20 | 3/20 |
| pairs-refresh | 28.76 | 37.64 | 24.02 | 1.22× | 1.53× | 17/20 | 18/20 |
| pairs-counter | 18.88 | 32.14 | 19.34 | 0.97× | 1.61× | 7/20 | 19/20 |
| pairs-engine | 23.88 | 37.42 | 22.70 | 1.05× | 1.62× | 13/20 | 20/20 |
| distinct-hot | 10.16 | 19.22 | 10.08 | 1.01× | 1.89× | 11/20 | 20/20 |
| distinct-one | 25.13 | 29.87 | 25.28 | 0.99× | 1.14× | 7/20 | 20/20 |
| distinct-wide | 15.78 | 18.71 | 14.23 | 1.02× | 1.28× | 11/20 | 20/20 |
| distinct-sparse | 7.24 | 7.33 | 7.49 | 0.98× | 0.97× | 9/20 | 6/20 |

[dense46a](dense46a.csv) · [dense46b](dense46b.csv)

