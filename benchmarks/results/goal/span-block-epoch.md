### span-block versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 220.22 | 428.62 | 223.07 | 1.00× | 1.87× | 7/16 | 16/16 |
| report-Q9-8 | 26.47 | 33.62 | 28.43 | 0.97× | 1.19× | 6/16 | 15/16 |
| report-Q14-8 | 50.73 | 77.18 | 50.83 | 1.02× | 1.55× | 11/16 | 16/16 |
| report-Q11-8 | 10.58 | 13.22 | 9.57 | 1.06× | 1.36× | 10/16 | 16/16 |
| pairs-refresh | 25.45 | 36.07 | 20.95 | 1.29× | 1.66× | 14/16 | 16/16 |
| pairs-taxi | 167.22 | 97.42 | 83.71 | 2.02× | 1.16× | 16/16 | 14/16 |
| pairs-engine | 20.03 | 36.97 | 19.36 | 1.04× | 1.81× | 12/16 | 16/16 |
| pairs-runs | 7.55 | 16.48 | 7.72 | 0.99× | 2.14× | 6/16 | 16/16 |
| pairs-shuffled | 23.05 | 29.66 | 22.75 | 1.05× | 1.44× | 13/16 | 16/16 |
| pairs-regions | 27.29 | 24.68 | 26.52 | 1.21× | 1.00× | 13/16 | 8/16 |
| pairs-counter | 16.45 | 35.29 | 16.94 | 0.99× | 2.08× | 5/16 | 15/16 |
| pairs-quantity | 638.99 | 540.69 | 633.18 | 0.98× | 0.87× | 8/16 | 2/16 |
| distinct-hot | 9.54 | 19.19 | 9.79 | 0.97× | 1.90× | 7/16 | 16/16 |
| distinct-sparse | 5.78 | 6.23 | 5.91 | 0.96× | 1.06× | 5/16 | 12/16 |
| distinct-wide | 10.54 | 19.92 | 11.63 | 0.93× | 1.63× | 7/16 | 16/16 |
| distinct-one | 25.09 | 30.77 | 24.97 | 1.02× | 1.23× | 9/16 | 14/16 |

[block46-a](block46-a.csv) · [block46-b](block46-b.csv)

