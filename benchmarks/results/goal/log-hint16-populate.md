### log-hint16 versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 223.66 | 429.74 | 233.77 | 0.89× | 1.96× | 3/10 | 10/10 |
| report-Q11-100 | 53.97 | 116.66 | 60.60 | 0.92× | 1.99× | 1/10 | 10/10 |
| report-Q14-100 | 408.75 | 950.50 | 414.67 | 1.04× | 2.25× | 6/10 | 10/10 |
| report-Q9-8 | 27.06 | 34.07 | 27.13 | 0.99× | 1.25× | 3/10 | 9/10 |
| report-Q11-8 | 10.39 | 14.00 | 9.86 | 1.01× | 1.47× | 5/10 | 10/10 |
| report-Q14-8 | 49.07 | 76.27 | 52.64 | 0.96× | 1.47× | 3/10 | 10/10 |
| pairs-runs | 8.84 | 19.35 | 10.05 | 0.96× | 2.03× | 2/10 | 10/10 |
| pairs-shuffled | 25.23 | 36.43 | 27.88 | 0.93× | 1.26× | 3/10 | 9/10 |
| pairs-taxi | 192.56 | 102.41 | 173.65 | 1.11× | 0.55× | 7/10 | 0/10 |
| pairs-quantity | 591.78 | 542.92 | 524.12 | 1.09× | 0.97× | 8/10 | 3/10 |
| pairs-regions | 22.84 | 19.78 | 23.12 | 0.99× | 0.84× | 5/10 | 2/10 |
| pairs-engine | 20.12 | 38.07 | 21.99 | 0.94× | 1.70× | 1/10 | 10/10 |
| pairs-counter | 16.98 | 34.73 | 16.60 | 0.99× | 1.90× | 5/10 | 10/10 |
| pairs-refresh | 24.53 | 36.12 | 25.16 | 0.97× | 1.37× | 4/10 | 10/10 |
| distinct-wide | 10.19 | 19.24 | 14.47 | 0.69× | 1.66× | 2/10 | 8/10 |
| distinct-sparse | 5.67 | 6.34 | 5.79 | 0.98× | 1.09× | 3/10 | 8/10 |
| distinct-hot | 8.96 | 17.99 | 9.19 | 0.97× | 1.90× | 4/10 | 10/10 |
| users8 | 9.27 | 23.11 | 9.38 | 0.99× | 2.46× | 4/10 | 10/10 |

[hint47-a](hint47-a.csv) · [hint47-b](hint47-b.csv)

