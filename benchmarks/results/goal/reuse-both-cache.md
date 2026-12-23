### reuse-both versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 219.03 | 442.84 | 248.33 | 0.96× | 1.88× | 6/12 | 11/12 |
| report-Q11-100 | 64.55 | 145.89 | 68.18 | 0.97× | 2.14× | 5/12 | 12/12 |
| report-Q14-100 | 413.92 | 1002.72 | 428.03 | 1.00× | 2.16× | 7/12 | 12/12 |
| report-Q9-8 | 25.65 | 33.19 | 25.00 | 1.02× | 1.30× | 9/12 | 12/12 |
| report-Q11-8 | 9.67 | 13.75 | 9.59 | 1.00× | 1.39× | 6/12 | 11/12 |
| report-Q14-8 | 50.13 | 85.83 | 53.00 | 0.97× | 1.53× | 3/12 | 12/12 |
| pairs-runs | 8.93 | 20.92 | 8.53 | 1.08× | 2.17× | 7/12 | 11/12 |
| pairs-shuffled | 21.88 | 29.15 | 19.76 | 1.10× | 1.45× | 11/12 | 12/12 |
| pairs-taxi | 179.80 | 104.00 | 88.86 | 2.06× | 1.19× | 12/12 | 11/12 |
| pairs-quantity | 611.25 | 551.89 | 608.05 | 1.03× | 0.85× | 8/12 | 3/12 |
| pairs-regions | 22.57 | 19.57 | 19.78 | 1.15× | 0.98× | 10/12 | 5/12 |
| pairs-engine | 19.77 | 37.56 | 18.83 | 1.04× | 1.94× | 9/12 | 12/12 |
| pairs-counter | 16.29 | 33.37 | 16.89 | 1.01× | 2.05× | 7/12 | 12/12 |
| pairs-refresh | 25.37 | 35.24 | 20.33 | 1.27× | 1.70× | 12/12 | 12/12 |
| distinct-wide | 9.17 | 17.66 | 11.93 | 0.77× | 1.53× | 5/12 | 12/12 |
| distinct-sparse | 5.92 | 7.40 | 6.38 | 0.97× | 1.13× | 4/12 | 11/12 |
| distinct-hot | 9.05 | 18.16 | 9.16 | 0.97× | 1.99× | 4/12 | 11/12 |
| users8 | 9.66 | 22.78 | 9.57 | 1.00× | 2.36× | 6/12 | 12/12 |
| distinct-one | 27.23 | 34.75 | 25.67 | 1.00× | 1.29× | 6/12 | 12/12 |
| report-Q15-8 | 52.25 | 59.54 | 51.14 | 1.03× | 1.15× | 8/12 | 12/12 |

[cache47-a](cache47-a.csv) · [cache47-b](cache47-b.csv)

