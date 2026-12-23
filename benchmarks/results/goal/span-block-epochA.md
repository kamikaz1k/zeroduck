### span-block versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 228.43 | 444.02 | 230.68 | 1.04× | 1.96× | 5/8 | 8/8 |
| report-Q9-8 | 26.47 | 35.31 | 29.95 | 0.92× | 1.15× | 3/8 | 8/8 |
| report-Q14-8 | 54.73 | 104.53 | 54.91 | 1.02× | 1.67× | 6/8 | 8/8 |
| report-Q11-8 | 10.58 | 13.06 | 9.62 | 1.02× | 1.30× | 4/8 | 8/8 |
| pairs-refresh | 25.45 | 36.44 | 20.95 | 1.26× | 1.66× | 7/8 | 8/8 |
| pairs-taxi | 164.84 | 97.19 | 83.25 | 1.98× | 1.14× | 8/8 | 7/8 |
| pairs-engine | 19.92 | 37.27 | 19.45 | 1.04× | 1.80× | 7/8 | 8/8 |
| pairs-runs | 7.27 | 15.57 | 7.28 | 0.99× | 2.13× | 3/8 | 8/8 |
| pairs-shuffled | 26.35 | 29.51 | 23.34 | 1.07× | 1.45× | 7/8 | 8/8 |
| pairs-regions | 25.32 | 21.91 | 21.91 | 1.18× | 0.92× | 6/8 | 2/8 |
| pairs-counter | 15.99 | 35.29 | 16.68 | 0.99× | 2.02× | 2/8 | 8/8 |
| pairs-quantity | 591.16 | 536.10 | 619.21 | 0.95× | 0.87× | 3/8 | 1/8 |
| distinct-hot | 9.34 | 19.93 | 10.90 | 0.94× | 1.85× | 2/8 | 8/8 |
| distinct-sparse | 5.59 | 6.11 | 5.91 | 0.94× | 1.03× | 1/8 | 5/8 |
| distinct-wide | 9.50 | 19.92 | 11.98 | 0.82× | 1.63× | 2/8 | 8/8 |
| distinct-one | 24.59 | 27.95 | 23.69 | 1.00× | 1.15× | 4/8 | 7/8 |

[block46-a](block46-a.csv)

