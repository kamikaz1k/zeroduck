### reuse-reg versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 219.03 | 442.84 | 226.54 | 1.01× | 1.94× | 7/12 | 12/12 |
| report-Q11-100 | 64.55 | 145.89 | 60.25 | 1.03× | 2.38× | 7/12 | 11/12 |
| report-Q14-100 | 413.92 | 1002.72 | 498.76 | 0.87× | 1.95× | 3/12 | 12/12 |
| report-Q9-8 | 25.65 | 33.19 | 25.65 | 1.00× | 1.29× | 6/12 | 11/12 |
| report-Q11-8 | 9.67 | 13.75 | 9.93 | 1.01× | 1.38× | 6/12 | 11/12 |
| report-Q14-8 | 50.13 | 85.83 | 52.13 | 0.95× | 1.51× | 1/12 | 12/12 |
| pairs-runs | 8.93 | 20.92 | 8.45 | 1.06× | 2.32× | 9/12 | 12/12 |
| pairs-shuffled | 21.88 | 29.15 | 21.47 | 1.03× | 1.36× | 8/12 | 12/12 |
| pairs-taxi | 179.80 | 104.00 | 173.98 | 0.98× | 0.59× | 4/12 | 0/12 |
| pairs-quantity | 611.25 | 551.89 | 606.23 | 1.01× | 0.99× | 6/12 | 5/12 |
| pairs-regions | 22.57 | 19.57 | 22.64 | 1.03× | 0.83× | 7/12 | 3/12 |
| pairs-engine | 19.77 | 37.56 | 19.77 | 1.00× | 1.84× | 6/12 | 12/12 |
| pairs-counter | 16.29 | 33.37 | 17.44 | 1.02× | 2.01× | 7/12 | 12/12 |
| pairs-refresh | 25.37 | 35.24 | 24.53 | 1.03× | 1.38× | 8/12 | 12/12 |
| distinct-wide | 9.17 | 17.66 | 10.41 | 0.95× | 1.76× | 6/12 | 12/12 |
| distinct-sparse | 5.92 | 7.40 | 6.27 | 0.93× | 1.16× | 4/12 | 8/12 |
| distinct-hot | 9.05 | 18.16 | 9.30 | 0.96× | 1.93× | 2/12 | 12/12 |
| users8 | 9.66 | 22.78 | 9.38 | 0.99× | 2.55× | 5/12 | 12/12 |
| distinct-one | 27.23 | 34.75 | 26.10 | 1.00× | 1.32× | 6/12 | 11/12 |
| report-Q15-8 | 52.25 | 59.54 | 51.92 | 1.00× | 1.14× | 6/12 | 11/12 |

[cache47-a](cache47-a.csv) · [cache47-b](cache47-b.csv)

