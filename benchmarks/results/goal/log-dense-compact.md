### log-dense versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 261.76 | 466.28 | 259.63 | 1.00× | 1.79× | 10/20 | 20/20 |
| report-Q9-8 | 29.72 | 34.68 | 28.90 | 1.04× | 1.18× | 14/20 | 20/20 |
| report-Q11-8 | 10.16 | 14.49 | 10.73 | 0.96× | 1.32× | 6/20 | 17/20 |
| report-Q14-8 | 53.58 | 82.06 | 55.01 | 0.99× | 1.50× | 8/20 | 20/20 |
| pairs-runs | 8.02 | 16.81 | 8.34 | 0.99× | 2.06× | 6/20 | 20/20 |
| pairs-shuffled | 22.01 | 31.21 | 22.38 | 0.99× | 1.39× | 9/20 | 19/20 |
| pairs-taxi | 188.05 | 101.63 | 187.00 | 1.03× | 0.54× | 11/20 | 0/20 |
| pairs-regions | 23.78 | 18.33 | 23.54 | 1.03× | 0.78× | 13/20 | 0/20 |
| pairs-refresh | 28.76 | 37.64 | 27.51 | 1.02× | 1.33× | 11/20 | 19/20 |
| pairs-counter | 18.88 | 32.14 | 18.98 | 1.00× | 1.69× | 10/20 | 20/20 |
| pairs-engine | 23.88 | 37.42 | 23.76 | 1.00× | 1.56× | 10/20 | 20/20 |
| distinct-hot | 10.16 | 19.22 | 10.48 | 0.98× | 1.86× | 9/20 | 20/20 |
| distinct-one | 25.13 | 29.87 | 25.62 | 0.99× | 1.13× | 7/20 | 19/20 |
| distinct-wide | 15.78 | 18.71 | 14.28 | 1.08× | 1.30× | 13/20 | 19/20 |
| distinct-sparse | 7.24 | 7.33 | 7.10 | 1.02× | 1.01× | 12/20 | 10/20 |

[dense46a](dense46a.csv) · [dense46b](dense46b.csv)

