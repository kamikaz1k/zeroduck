### counter-cached versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-runs | 7.87 | 17.04 | 7.96 | 1.00× | 2.12× | 6/12 | 12/12 |
| pairs-shuffled | 20.73 | 27.05 | 21.00 | 0.98× | 1.29× | 4/12 | 12/12 |
| distinct-wide | 14.64 | 19.33 | 15.82 | 0.94× | 1.24× | 5/12 | 11/12 |
| distinct-hot | 9.55 | 18.75 | 9.79 | 0.99× | 1.88× | 5/12 | 12/12 |
| distinct-one | 22.49 | 26.48 | 22.63 | 0.98× | 1.17× | 4/12 | 11/12 |
| distinct-sparse | 6.91 | 6.30 | 6.48 | 1.03× | 0.95× | 7/12 | 3/12 |
| report-Q9-8 | 27.91 | 34.40 | 29.22 | 0.98× | 1.16× | 4/12 | 11/12 |
| report-Q11-8 | 9.16 | 12.71 | 9.68 | 1.00× | 1.34× | 6/12 | 12/12 |
| report-Q14-8 | 52.66 | 74.41 | 57.89 | 0.99× | 1.31× | 6/12 | 9/12 |
| report-Q9-100 | 235.12 | 398.77 | 224.87 | 1.02× | 1.73× | 9/12 | 11/12 |
| report-Q11-100 | 64.79 | 114.39 | 64.18 | 1.01× | 1.76× | 7/12 | 11/12 |
| report-Q14-100 | 443.92 | 850.20 | 433.98 | 0.99× | 1.83× | 6/12 | 10/12 |

[counter46a](counter46a.csv)

