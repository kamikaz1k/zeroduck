### reuse-reg versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-8 | 52.99 | 61.07 | 54.05 | 1.00× | 1.15× | 3/6 | 6/6 |
| distinct-one | 28.20 | 36.88 | 26.10 | 1.06× | 1.41× | 4/6 | 6/6 |
| users8 | 9.66 | 22.78 | 9.25 | 1.12× | 2.58× | 4/6 | 6/6 |
| distinct-hot | 9.05 | 17.87 | 9.27 | 0.99× | 1.99× | 2/6 | 6/6 |
| distinct-sparse | 5.92 | 6.86 | 6.38 | 0.87× | 0.98× | 1/6 | 2/6 |
| distinct-wide | 9.11 | 17.91 | 12.10 | 0.82× | 1.52× | 1/6 | 6/6 |
| pairs-refresh | 24.50 | 35.41 | 23.85 | 1.01× | 1.48× | 4/6 | 6/6 |
| pairs-counter | 19.03 | 36.26 | 17.31 | 1.04× | 2.01× | 5/6 | 6/6 |
| pairs-engine | 19.60 | 34.76 | 19.45 | 1.00× | 1.78× | 3/6 | 6/6 |
| pairs-regions | 23.02 | 19.78 | 23.77 | 1.03× | 0.88× | 3/6 | 2/6 |
| pairs-quantity | 577.93 | 509.98 | 606.23 | 0.90× | 0.81× | 2/6 | 1/6 |
| pairs-taxi | 191.02 | 117.26 | 250.48 | 0.80× | 0.49× | 1/6 | 0/6 |
| pairs-shuffled | 21.62 | 27.70 | 20.48 | 1.08× | 1.37× | 6/6 | 6/6 |
| pairs-runs | 7.81 | 18.57 | 7.35 | 1.06× | 2.53× | 6/6 | 6/6 |
| report-Q14-8 | 47.62 | 74.88 | 48.04 | 0.99× | 1.55× | 0/6 | 6/6 |
| report-Q11-8 | 9.32 | 13.23 | 9.27 | 0.98× | 1.38× | 2/6 | 6/6 |
| report-Q9-8 | 25.54 | 33.19 | 26.66 | 0.96× | 1.27× | 1/6 | 5/6 |
| report-Q14-100 | 430.20 | 1134.34 | 580.25 | 0.71× | 1.89× | 1/6 | 6/6 |
| report-Q11-100 | 65.80 | 156.44 | 60.25 | 1.07× | 2.47× | 4/6 | 6/6 |
| report-Q9-100 | 249.14 | 558.45 | 260.80 | 0.97× | 1.91× | 2/6 | 6/6 |

[cache47-b](cache47-b.csv)

