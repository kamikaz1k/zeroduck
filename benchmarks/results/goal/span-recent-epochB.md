### span-recent versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| distinct-one | 26.66 | 33.52 | 27.73 | 0.96× | 1.28× | 3/8 | 8/8 |
| distinct-wide | 13.90 | 20.99 | 12.63 | 1.07× | 1.72× | 5/8 | 8/8 |
| distinct-sparse | 5.87 | 6.72 | 5.99 | 1.00× | 1.11× | 4/8 | 7/8 |
| distinct-hot | 10.14 | 19.19 | 9.88 | 1.04× | 1.92× | 4/8 | 8/8 |
| pairs-quantity | 684.21 | 553.47 | 600.55 | 1.06× | 0.93× | 5/8 | 3/8 |
| pairs-counter | 16.62 | 34.41 | 18.27 | 0.91× | 1.86× | 0/8 | 8/8 |
| pairs-regions | 36.50 | 35.59 | 34.79 | 1.33× | 1.05× | 6/8 | 5/8 |
| pairs-shuffled | 23.00 | 30.22 | 21.33 | 1.04× | 1.42× | 6/8 | 8/8 |
| pairs-runs | 8.12 | 17.54 | 7.87 | 1.02× | 2.22× | 5/8 | 8/8 |
| pairs-engine | 21.16 | 36.97 | 20.68 | 1.02× | 1.82× | 5/8 | 8/8 |
| pairs-taxi | 173.26 | 97.42 | 82.75 | 2.13× | 1.18× | 8/8 | 8/8 |
| pairs-refresh | 26.63 | 35.56 | 19.39 | 1.29× | 1.71× | 7/8 | 8/8 |
| report-Q11-8 | 10.69 | 13.35 | 10.35 | 0.97× | 1.39× | 3/8 | 7/8 |
| report-Q14-8 | 49.23 | 72.85 | 48.29 | 0.99× | 1.50× | 3/8 | 8/8 |
| report-Q9-8 | 26.34 | 33.61 | 26.00 | 0.98× | 1.30× | 3/8 | 8/8 |
| report-Q9-100 | 205.69 | 420.15 | 213.74 | 0.97× | 1.95× | 3/8 | 8/8 |

[block46-b](block46-b.csv)

