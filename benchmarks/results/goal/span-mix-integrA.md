### span-mix versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 440.12 | 564.84 | 396.81 | 1.32× | 1.92× | 7/10 | 8/10 |
| pairs-refresh | 30.45 | 36.80 | 33.69 | 0.93× | 1.16× | 4/10 | 7/10 |
| pairs-shuffled | 29.60 | 39.15 | 26.32 | 1.09× | 1.50× | 7/10 | 10/10 |
| pairs-runs | 9.38 | 21.23 | 9.28 | 0.98× | 2.38× | 3/10 | 10/10 |
| pairs-taxi | 315.56 | 161.53 | 345.07 | 0.91× | 0.47× | 3/10 | 3/10 |
| pairs-counter | 18.87 | 34.09 | 18.16 | 0.99× | 1.90× | 5/10 | 9/10 |
| pairs-engine | 28.33 | 46.61 | 26.11 | 1.05× | 1.75× | 5/10 | 10/10 |
| pairs-regions | 33.33 | 31.51 | 39.97 | 0.94× | 0.94× | 4/10 | 4/10 |
| report-Q9-8 | 26.27 | 37.12 | 29.16 | 0.97× | 1.32× | 3/10 | 9/10 |
| report-Q11-8 | 9.16 | 13.94 | 7.89 | 1.10× | 1.65× | 8/10 | 10/10 |
| report-Q14-8 | 76.61 | 100.67 | 59.76 | 1.11× | 1.73× | 7/10 | 9/10 |
| distinct-wide | 16.81 | 23.54 | 11.33 | 1.30× | 2.33× | 8/10 | 10/10 |
| distinct-one | 28.41 | 34.34 | 26.44 | 1.20× | 1.26× | 7/10 | 8/10 |

[integr46-a](integr46-a.csv)

