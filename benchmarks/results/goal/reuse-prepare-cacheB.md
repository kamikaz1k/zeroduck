### reuse-prepare versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-8 | 52.99 | 61.07 | 53.35 | 1.03× | 1.14× | 5/6 | 6/6 |
| distinct-one | 28.20 | 36.88 | 26.96 | 1.03× | 1.27× | 4/6 | 4/6 |
| users8 | 9.66 | 22.78 | 9.69 | 1.01× | 2.47× | 5/6 | 6/6 |
| distinct-hot | 9.05 | 17.87 | 9.08 | 0.98× | 1.94× | 2/6 | 6/6 |
| distinct-sparse | 5.92 | 6.86 | 6.40 | 0.91× | 1.00× | 1/6 | 2/6 |
| distinct-wide | 9.11 | 17.91 | 12.78 | 0.84× | 1.37× | 3/6 | 6/6 |
| pairs-refresh | 24.50 | 35.41 | 24.22 | 1.01× | 1.43× | 4/6 | 6/6 |
| pairs-counter | 19.03 | 36.26 | 20.31 | 0.97× | 1.83× | 3/6 | 5/6 |
| pairs-engine | 19.60 | 34.76 | 19.25 | 1.02× | 1.80× | 5/6 | 6/6 |
| pairs-regions | 23.02 | 19.78 | 24.07 | 0.97× | 0.81× | 2/6 | 1/6 |
| pairs-quantity | 577.93 | 509.98 | 625.31 | 0.93× | 0.83× | 0/6 | 1/6 |
| pairs-taxi | 191.02 | 117.26 | 186.36 | 1.03× | 0.54× | 3/6 | 0/6 |
| pairs-shuffled | 21.62 | 27.70 | 21.40 | 1.00× | 1.28× | 3/6 | 6/6 |
| pairs-runs | 7.81 | 18.57 | 7.71 | 0.98× | 2.10× | 2/6 | 6/6 |
| report-Q14-8 | 47.62 | 74.88 | 48.60 | 1.00× | 1.54× | 2/6 | 6/6 |
| report-Q11-8 | 9.32 | 13.23 | 9.26 | 0.98× | 1.42× | 3/6 | 6/6 |
| report-Q9-8 | 25.54 | 33.19 | 26.50 | 0.98× | 1.29× | 1/6 | 4/6 |
| report-Q14-100 | 430.20 | 1134.34 | 447.98 | 1.04× | 2.42× | 3/6 | 6/6 |
| report-Q11-100 | 65.80 | 156.44 | 70.81 | 0.94× | 2.32× | 2/6 | 5/6 |
| report-Q9-100 | 249.14 | 558.45 | 241.64 | 1.01× | 1.98× | 3/6 | 6/6 |

[cache47-b](cache47-b.csv)

