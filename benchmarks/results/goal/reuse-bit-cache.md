### reuse-bit versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 219.03 | 442.84 | 239.98 | 0.98× | 1.86× | 5/12 | 12/12 |
| report-Q11-100 | 64.55 | 145.89 | 66.78 | 0.97× | 2.16× | 5/12 | 12/12 |
| report-Q14-100 | 413.92 | 1002.72 | 450.72 | 1.01× | 2.24× | 7/12 | 12/12 |
| report-Q9-8 | 25.65 | 33.19 | 25.39 | 1.00× | 1.28× | 5/12 | 12/12 |
| report-Q11-8 | 9.67 | 13.75 | 9.65 | 1.00× | 1.40× | 6/12 | 11/12 |
| report-Q14-8 | 50.13 | 85.83 | 52.29 | 0.96× | 1.50× | 3/12 | 12/12 |
| pairs-runs | 8.93 | 20.92 | 8.89 | 0.95× | 2.08× | 5/12 | 11/12 |
| pairs-shuffled | 21.88 | 29.15 | 20.44 | 1.06× | 1.38× | 11/12 | 11/12 |
| pairs-taxi | 179.80 | 104.00 | 92.47 | 1.83× | 1.13× | 10/12 | 9/12 |
| pairs-quantity | 611.25 | 551.89 | 626.61 | 0.98× | 0.87× | 6/12 | 2/12 |
| pairs-regions | 22.57 | 19.57 | 20.23 | 1.12× | 0.95× | 9/12 | 4/12 |
| pairs-engine | 19.77 | 37.56 | 19.44 | 1.03× | 1.88× | 8/12 | 12/12 |
| pairs-counter | 16.29 | 33.37 | 17.22 | 0.96× | 1.97× | 5/12 | 12/12 |
| pairs-refresh | 25.37 | 35.24 | 19.17 | 1.29× | 1.78× | 12/12 | 12/12 |
| distinct-wide | 9.17 | 17.66 | 10.37 | 0.99× | 1.81× | 6/12 | 11/12 |
| distinct-sparse | 5.92 | 7.40 | 6.48 | 0.94× | 1.06× | 5/12 | 9/12 |
| distinct-hot | 9.05 | 18.16 | 9.55 | 0.93× | 1.89× | 2/12 | 12/12 |
| users8 | 9.66 | 22.78 | 8.99 | 1.05× | 2.58× | 7/12 | 12/12 |
| distinct-one | 27.23 | 34.75 | 27.19 | 0.94× | 1.16× | 4/12 | 10/12 |
| report-Q15-8 | 52.25 | 59.54 | 52.04 | 0.99× | 1.12× | 5/12 | 11/12 |

[cache47-a](cache47-a.csv) · [cache47-b](cache47-b.csv)

