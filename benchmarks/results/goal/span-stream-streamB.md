### span-stream versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| distinct-one | 23.55 | 28.86 | 24.05 | 1.02× | 1.26× | 6/12 | 12/12 |
| distinct-wide | 10.29 | 17.56 | 10.38 | 0.87× | 1.69× | 4/12 | 11/12 |
| distinct-sparse | 6.04 | 6.89 | 6.13 | 0.99× | 1.06× | 5/12 | 8/12 |
| distinct-hot | 9.32 | 17.15 | 8.99 | 1.03× | 1.88× | 11/12 | 12/12 |
| pairs-counter | 16.69 | 35.40 | 16.45 | 1.01× | 2.06× | 7/12 | 12/12 |
| pairs-taxi | 183.71 | 104.97 | 177.34 | 1.00× | 0.58× | 6/12 | 0/12 |
| pairs-regions | 21.41 | 17.24 | 21.43 | 1.01× | 0.81× | 6/12 | 0/12 |
| pairs-engine | 20.16 | 36.39 | 20.51 | 1.00× | 1.84× | 8/12 | 12/12 |
| pairs-quantity | 604.28 | 637.66 | 605.65 | 0.97× | 1.07× | 5/12 | 8/12 |
| pairs-refresh | 26.84 | 38.57 | 26.39 | 1.00× | 1.45× | 6/12 | 12/12 |
| pairs-runs | 7.56 | 16.43 | 7.22 | 1.03× | 2.28× | 9/12 | 12/12 |
| pairs-shuffled | 21.27 | 28.72 | 21.20 | 1.00× | 1.34× | 5/12 | 12/12 |
| report-Q14-8 | 49.29 | 75.46 | 51.62 | 1.00× | 1.49× | 6/12 | 12/12 |
| report-Q11-8 | 9.76 | 13.54 | 9.74 | 1.02× | 1.40× | 7/12 | 11/12 |
| report-Q9-8 | 25.95 | 31.89 | 25.26 | 1.04× | 1.23× | 9/12 | 12/12 |
| report-Q9-100 | 228.51 | 450.77 | 228.64 | 1.01× | 1.96× | 7/12 | 12/12 |

[stream46-b](stream46-b.csv)

