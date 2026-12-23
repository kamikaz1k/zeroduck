### null-marker versus composite-offsets and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | composite-offsets | DuckDB | Candidate | vs composite-offsets | vs DuckDB | Wins vs composite-offsets | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 233.13 | 439.62 | 229.72 | 0.99× | 1.89× | 3/6 | 6/6 |
| report-Q11-100 | 53.12 | 111.46 | 50.73 | 1.04× | 2.20× | 6/6 | 6/6 |
| report-Q14-100 | 376.25 | 816.55 | 378.62 | 1.01× | 2.21× | 3/6 | 6/6 |
| report-Q9-8 | 25.96 | 31.91 | 25.06 | 1.01× | 1.26× | 3/6 | 6/6 |
| report-Q11-8 | 9.33 | 13.47 | 9.77 | 0.94× | 1.42× | 2/6 | 6/6 |
| report-Q14-8 | 46.33 | 73.92 | 44.26 | 1.04× | 1.66× | 5/6 | 6/6 |
| pairs-runs | 7.15 | 15.02 | 7.38 | 0.97× | 2.06× | 1/6 | 6/6 |
| pairs-shuffled | 20.82 | 27.74 | 21.50 | 1.00× | 1.31× | 3/6 | 5/6 |
| pairs-taxi | 186.84 | 101.91 | 210.18 | 0.89× | 0.50× | 2/6 | 0/6 |
| pairs-quantity | 570.70 | 496.22 | 530.61 | 1.05× | 0.86× | 4/6 | 1/6 |
| pairs-regions | 21.65 | 17.12 | 21.86 | 1.01× | 0.79× | 3/6 | 0/6 |
| pairs-engine | 22.57 | 41.79 | 23.38 | 0.97× | 1.77× | 2/6 | 6/6 |
| pairs-counter | 15.20 | 29.14 | 15.74 | 0.98× | 1.88× | 1/6 | 6/6 |
| pairs-refresh | 24.56 | 34.67 | 24.64 | 1.02× | 1.37× | 4/6 | 6/6 |
| distinct-wide | 8.44 | 18.06 | 11.74 | 0.71× | 1.52× | 2/6 | 6/6 |
| distinct-sparse | 6.46 | 7.36 | 6.47 | 0.98× | 1.10× | 2/6 | 5/6 |
| distinct-hot | 10.97 | 20.17 | 11.02 | 1.03× | 2.00× | 3/6 | 6/6 |
| users8 | 11.44 | 25.91 | 10.03 | 0.98× | 2.43× | 3/6 | 6/6 |
| report-Q15-100 | 330.34 | 554.14 | 334.62 | 0.99× | 1.66× | 1/6 | 6/6 |
| composite-wide | 31.54 | 23.09 | 34.22 | 1.06× | 0.64× | 5/6 | 0/6 |
| mix-high | 17.22 | 12.95 | 17.52 | 0.90× | 0.69× | 2/6 | 0/6 |
| distinct-one | 22.42 | 26.27 | 22.27 | 1.01× | 1.17× | 3/6 | 6/6 |

[marker47-a](marker47-a.csv)

