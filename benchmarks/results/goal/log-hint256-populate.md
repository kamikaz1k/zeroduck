### log-hint256 versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 223.66 | 429.74 | 212.88 | 0.97× | 1.96× | 4/10 | 10/10 |
| report-Q11-100 | 53.97 | 116.66 | 56.33 | 0.98× | 2.13× | 3/10 | 10/10 |
| report-Q14-100 | 408.75 | 950.50 | 407.45 | 0.98× | 2.22× | 4/10 | 10/10 |
| report-Q9-8 | 27.06 | 34.07 | 27.23 | 0.96× | 1.22× | 3/10 | 8/10 |
| report-Q11-8 | 10.39 | 14.00 | 10.15 | 0.98× | 1.45× | 4/10 | 9/10 |
| report-Q14-8 | 49.07 | 76.27 | 48.46 | 1.01× | 1.54× | 7/10 | 10/10 |
| pairs-runs | 8.84 | 19.35 | 8.82 | 1.02× | 2.27× | 7/10 | 10/10 |
| pairs-shuffled | 25.23 | 36.43 | 27.49 | 0.89× | 1.16× | 2/10 | 10/10 |
| pairs-taxi | 192.56 | 102.41 | 167.94 | 1.09× | 0.54× | 7/10 | 0/10 |
| pairs-quantity | 591.78 | 542.92 | 541.60 | 1.04× | 0.98× | 5/10 | 4/10 |
| pairs-regions | 22.84 | 19.78 | 23.88 | 0.98× | 0.83× | 4/10 | 0/10 |
| pairs-engine | 20.12 | 38.07 | 23.62 | 0.86× | 1.62× | 1/10 | 9/10 |
| pairs-counter | 16.98 | 34.73 | 17.98 | 1.00× | 1.89× | 5/10 | 10/10 |
| pairs-refresh | 24.53 | 36.12 | 26.80 | 0.92× | 1.32× | 3/10 | 9/10 |
| distinct-wide | 10.19 | 19.24 | 12.89 | 0.75× | 1.56× | 1/10 | 9/10 |
| distinct-sparse | 5.67 | 6.34 | 5.84 | 0.98× | 1.10× | 4/10 | 8/10 |
| distinct-hot | 8.96 | 17.99 | 11.64 | 0.76× | 1.52× | 0/10 | 10/10 |
| users8 | 9.27 | 23.11 | 9.25 | 1.00× | 2.54× | 5/10 | 10/10 |

[hint47-a](hint47-a.csv) · [hint47-b](hint47-b.csv)

