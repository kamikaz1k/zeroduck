### span-recent versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| distinct-one | 23.55 | 28.86 | 23.98 | 1.00× | 1.23× | 6/12 | 12/12 |
| distinct-wide | 10.29 | 17.56 | 13.08 | 0.86× | 1.61× | 1/12 | 12/12 |
| distinct-sparse | 6.04 | 6.89 | 6.52 | 0.97× | 1.06× | 5/12 | 8/12 |
| distinct-hot | 9.32 | 17.15 | 9.43 | 0.99× | 1.85× | 5/12 | 12/12 |
| pairs-counter | 16.69 | 35.40 | 16.83 | 0.99× | 2.02× | 5/12 | 12/12 |
| pairs-taxi | 183.71 | 104.97 | 86.53 | 1.98× | 1.19× | 12/12 | 10/12 |
| pairs-regions | 21.41 | 17.24 | 18.71 | 1.15× | 0.94× | 12/12 | 2/12 |
| pairs-engine | 20.16 | 36.39 | 19.87 | 1.04× | 1.80× | 9/12 | 11/12 |
| pairs-quantity | 604.28 | 637.66 | 659.85 | 0.90× | 0.92× | 3/12 | 5/12 |
| pairs-refresh | 26.84 | 38.57 | 22.25 | 1.22× | 1.75× | 10/12 | 12/12 |
| pairs-runs | 7.56 | 16.43 | 7.59 | 1.00× | 2.26× | 7/12 | 12/12 |
| pairs-shuffled | 21.27 | 28.72 | 20.31 | 1.05× | 1.41× | 10/12 | 12/12 |
| report-Q14-8 | 49.29 | 75.46 | 49.49 | 1.00× | 1.53× | 4/12 | 12/12 |
| report-Q11-8 | 9.76 | 13.54 | 10.33 | 0.92× | 1.35× | 4/12 | 11/12 |
| report-Q9-8 | 25.95 | 31.89 | 25.94 | 0.99× | 1.21× | 5/12 | 11/12 |
| report-Q9-100 | 228.51 | 450.77 | 225.88 | 0.97× | 1.86× | 5/12 | 12/12 |

[stream46-b](stream46-b.csv)

