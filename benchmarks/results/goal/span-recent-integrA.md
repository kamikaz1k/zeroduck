### span-recent versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 440.12 | 564.84 | 351.12 | 1.39× | 1.97× | 7/10 | 8/10 |
| pairs-refresh | 30.45 | 36.80 | 24.47 | 1.26× | 1.65× | 9/10 | 10/10 |
| pairs-shuffled | 29.60 | 39.15 | 23.59 | 1.06× | 1.48× | 5/10 | 9/10 |
| pairs-runs | 9.38 | 21.23 | 8.94 | 1.02× | 2.43× | 5/10 | 10/10 |
| pairs-taxi | 315.56 | 161.53 | 144.12 | 2.03× | 1.16× | 10/10 | 6/10 |
| pairs-counter | 18.87 | 34.09 | 17.38 | 1.10× | 1.96× | 9/10 | 10/10 |
| pairs-engine | 28.33 | 46.61 | 21.24 | 1.15× | 1.99× | 9/10 | 10/10 |
| pairs-regions | 33.33 | 31.51 | 32.97 | 1.12× | 1.05× | 7/10 | 6/10 |
| report-Q9-8 | 26.27 | 37.12 | 26.10 | 1.06× | 1.42× | 6/10 | 10/10 |
| report-Q11-8 | 9.16 | 13.94 | 8.42 | 1.10× | 1.64× | 9/10 | 10/10 |
| report-Q14-8 | 76.61 | 100.67 | 59.97 | 1.18× | 1.52× | 9/10 | 9/10 |
| distinct-wide | 16.81 | 23.54 | 13.11 | 1.07× | 1.83× | 7/10 | 10/10 |
| distinct-one | 28.41 | 34.34 | 26.13 | 1.10× | 1.22× | 8/10 | 9/10 |

[integr46-a](integr46-a.csv)

