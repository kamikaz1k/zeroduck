### span-block versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| distinct-one | 26.66 | 33.52 | 25.92 | 1.03× | 1.34× | 5/8 | 7/8 |
| distinct-wide | 13.90 | 20.99 | 11.63 | 1.09× | 1.64× | 5/8 | 8/8 |
| distinct-sparse | 5.87 | 6.72 | 5.96 | 0.99× | 1.12× | 4/8 | 7/8 |
| distinct-hot | 10.14 | 19.19 | 9.79 | 1.03× | 1.95× | 5/8 | 8/8 |
| pairs-quantity | 684.21 | 553.47 | 677.33 | 1.04× | 0.85× | 5/8 | 1/8 |
| pairs-counter | 16.62 | 34.41 | 17.31 | 0.98× | 2.10× | 3/8 | 7/8 |
| pairs-regions | 36.50 | 35.59 | 30.88 | 1.26× | 1.06× | 7/8 | 6/8 |
| pairs-shuffled | 23.00 | 30.22 | 21.49 | 1.03× | 1.40× | 6/8 | 8/8 |
| pairs-runs | 8.12 | 17.54 | 8.12 | 0.99× | 2.18× | 3/8 | 8/8 |
| pairs-engine | 21.16 | 36.97 | 19.36 | 1.05× | 1.86× | 5/8 | 8/8 |
| pairs-taxi | 173.26 | 97.42 | 84.97 | 2.03× | 1.18× | 8/8 | 7/8 |
| pairs-refresh | 26.63 | 35.56 | 21.86 | 1.31× | 1.68× | 7/8 | 8/8 |
| report-Q11-8 | 10.69 | 13.35 | 9.53 | 1.08× | 1.41× | 6/8 | 8/8 |
| report-Q14-8 | 49.23 | 72.85 | 48.20 | 1.01× | 1.49× | 5/8 | 8/8 |
| report-Q9-8 | 26.34 | 33.61 | 26.08 | 0.99× | 1.30× | 3/8 | 7/8 |
| report-Q9-100 | 205.69 | 420.15 | 216.01 | 0.99× | 1.85× | 2/8 | 8/8 |

[block46-b](block46-b.csv)

