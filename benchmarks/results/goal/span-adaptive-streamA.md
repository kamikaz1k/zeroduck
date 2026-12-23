### span-adaptive versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 222.40 | 504.06 | 257.50 | 0.94× | 1.95× | 5/12 | 12/12 |
| report-Q9-8 | 25.02 | 34.38 | 25.60 | 0.98× | 1.32× | 4/12 | 12/12 |
| report-Q11-8 | 10.23 | 14.86 | 9.60 | 1.05× | 1.57× | 9/12 | 12/12 |
| report-Q14-8 | 54.87 | 85.61 | 50.63 | 1.07× | 1.65× | 9/12 | 12/12 |
| pairs-shuffled | 22.60 | 31.84 | 21.43 | 1.06× | 1.47× | 10/12 | 12/12 |
| pairs-runs | 7.87 | 16.78 | 7.91 | 0.99× | 2.10× | 5/12 | 12/12 |
| pairs-refresh | 27.83 | 40.21 | 23.96 | 1.15× | 1.64× | 11/12 | 12/12 |
| pairs-quantity | 680.26 | 619.90 | 677.18 | 1.00× | 0.85× | 6/12 | 4/12 |
| pairs-engine | 26.76 | 45.09 | 23.80 | 1.00× | 1.88× | 6/12 | 12/12 |
| pairs-regions | 23.01 | 18.40 | 19.93 | 1.16× | 0.94× | 11/12 | 3/12 |
| pairs-taxi | 183.39 | 115.78 | 98.34 | 1.95× | 1.17× | 12/12 | 11/12 |
| pairs-counter | 15.53 | 31.83 | 16.14 | 0.97× | 1.94× | 4/12 | 12/12 |
| distinct-hot | 9.81 | 18.69 | 9.47 | 1.02× | 1.95× | 7/12 | 12/12 |
| distinct-sparse | 5.72 | 6.45 | 5.74 | 1.00× | 1.11× | 7/12 | 11/12 |
| distinct-wide | 10.29 | 18.10 | 11.43 | 0.95× | 1.68× | 4/12 | 12/12 |
| distinct-one | 23.99 | 29.16 | 25.14 | 0.92× | 1.11× | 3/12 | 10/12 |

[stream46-a](stream46-a.csv)

