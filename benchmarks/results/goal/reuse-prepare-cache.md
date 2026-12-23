### reuse-prepare versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 219.03 | 442.84 | 212.38 | 0.99× | 1.97× | 5/12 | 12/12 |
| report-Q11-100 | 64.55 | 145.89 | 66.56 | 0.92× | 2.19× | 4/12 | 11/12 |
| report-Q14-100 | 413.92 | 1002.72 | 407.91 | 1.08× | 2.27× | 7/12 | 12/12 |
| report-Q9-8 | 25.65 | 33.19 | 25.47 | 0.99× | 1.27× | 4/12 | 10/12 |
| report-Q11-8 | 9.67 | 13.75 | 10.26 | 0.99× | 1.33× | 6/12 | 12/12 |
| report-Q14-8 | 50.13 | 85.83 | 49.18 | 1.00× | 1.69× | 6/12 | 12/12 |
| pairs-runs | 8.93 | 20.92 | 8.22 | 0.99× | 2.17× | 5/12 | 12/12 |
| pairs-shuffled | 21.88 | 29.15 | 22.01 | 0.99× | 1.32× | 6/12 | 12/12 |
| pairs-taxi | 179.80 | 104.00 | 175.51 | 1.05× | 0.57× | 7/12 | 0/12 |
| pairs-quantity | 611.25 | 551.89 | 638.31 | 0.97× | 0.83× | 3/12 | 3/12 |
| pairs-regions | 22.57 | 19.57 | 22.76 | 0.97× | 0.81× | 4/12 | 1/12 |
| pairs-engine | 19.77 | 37.56 | 20.43 | 1.02× | 1.80× | 9/12 | 12/12 |
| pairs-counter | 16.29 | 33.37 | 19.40 | 0.96× | 1.89× | 3/12 | 11/12 |
| pairs-refresh | 25.37 | 35.24 | 24.74 | 1.01× | 1.37× | 7/12 | 12/12 |
| distinct-wide | 9.17 | 17.66 | 11.24 | 0.99× | 1.60× | 6/12 | 12/12 |
| distinct-sparse | 5.92 | 7.40 | 6.15 | 0.92× | 1.07× | 4/12 | 7/12 |
| distinct-hot | 9.05 | 18.16 | 8.78 | 1.01× | 2.03× | 7/12 | 12/12 |
| users8 | 9.66 | 22.78 | 9.35 | 1.01× | 2.49× | 9/12 | 12/12 |
| distinct-one | 27.23 | 34.75 | 25.08 | 1.03× | 1.32× | 8/12 | 10/12 |
| report-Q15-8 | 52.25 | 59.54 | 53.84 | 0.99× | 1.12× | 5/12 | 11/12 |

[cache47-a](cache47-a.csv) · [cache47-b](cache47-b.csv)

