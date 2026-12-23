### log-private versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-runs | 7.87 | 17.04 | 8.01 | 0.97× | 2.09× | 3/12 | 11/12 |
| pairs-shuffled | 20.73 | 27.05 | 20.75 | 0.99× | 1.34× | 5/12 | 12/12 |
| distinct-wide | 14.64 | 19.33 | 14.88 | 1.03× | 1.34× | 7/12 | 12/12 |
| distinct-hot | 9.55 | 18.75 | 10.12 | 1.08× | 2.00× | 8/12 | 12/12 |
| distinct-one | 22.49 | 26.48 | 21.93 | 1.01× | 1.20× | 8/12 | 12/12 |
| distinct-sparse | 6.91 | 6.30 | 6.64 | 1.02× | 0.95× | 7/12 | 2/12 |
| report-Q9-8 | 27.91 | 34.40 | 29.45 | 0.99× | 1.21× | 6/12 | 11/12 |
| report-Q11-8 | 9.16 | 12.71 | 9.39 | 0.98× | 1.36× | 5/12 | 12/12 |
| report-Q14-8 | 52.66 | 74.41 | 51.85 | 1.02× | 1.43× | 7/12 | 11/12 |
| report-Q9-100 | 235.12 | 398.77 | 231.74 | 1.01× | 1.67× | 6/12 | 12/12 |
| report-Q11-100 | 64.79 | 114.39 | 66.09 | 0.98× | 1.79× | 6/12 | 12/12 |
| report-Q14-100 | 443.92 | 850.20 | 443.23 | 0.99× | 1.85× | 6/12 | 12/12 |

[counter46a](counter46a.csv)

