### null-marker versus composite-offsets and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | composite-offsets | DuckDB | Candidate | vs composite-offsets | vs DuckDB | Wins vs composite-offsets | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 207.34 | 393.14 | 206.70 | 1.00× | 1.88× | 7/12 | 12/12 |
| report-Q11-100 | 54.06 | 111.46 | 52.03 | 1.04× | 2.20× | 9/12 | 12/12 |
| report-Q14-100 | 383.92 | 856.64 | 388.39 | 1.03× | 2.27× | 6/12 | 12/12 |
| report-Q9-8 | 25.59 | 32.83 | 25.01 | 1.01× | 1.30× | 8/12 | 12/12 |
| report-Q11-8 | 9.26 | 13.38 | 9.52 | 0.98× | 1.45× | 5/12 | 12/12 |
| report-Q14-8 | 46.79 | 73.00 | 44.12 | 1.07× | 1.65× | 11/12 | 12/12 |
| pairs-runs | 7.23 | 15.24 | 7.29 | 0.98× | 2.09× | 5/12 | 12/12 |
| pairs-shuffled | 20.99 | 27.41 | 21.34 | 1.00× | 1.31× | 5/12 | 11/12 |
| pairs-taxi | 162.45 | 94.77 | 172.70 | 0.95× | 0.54× | 4/12 | 0/12 |
| pairs-quantity | 571.67 | 505.90 | 554.54 | 1.04× | 0.89× | 7/12 | 3/12 |
| pairs-regions | 21.52 | 16.54 | 21.57 | 1.02× | 0.79× | 8/12 | 0/12 |
| pairs-engine | 21.41 | 36.27 | 22.63 | 1.00× | 1.76× | 5/12 | 12/12 |
| pairs-counter | 15.72 | 31.89 | 15.92 | 0.99× | 1.92× | 4/12 | 12/12 |
| pairs-refresh | 23.57 | 32.88 | 24.24 | 0.99× | 1.35× | 6/12 | 12/12 |
| distinct-wide | 9.13 | 17.57 | 10.22 | 1.00× | 1.70× | 6/12 | 12/12 |
| distinct-sparse | 5.99 | 6.73 | 6.16 | 0.98× | 1.10× | 5/12 | 9/12 |
| distinct-hot | 9.06 | 17.51 | 9.57 | 1.00× | 1.91× | 6/12 | 12/12 |
| users8 | 10.48 | 24.59 | 9.56 | 1.06× | 2.53× | 8/12 | 12/12 |
| report-Q15-100 | 331.66 | 560.61 | 338.97 | 0.98× | 1.60× | 3/12 | 11/12 |
| composite-wide | 31.19 | 21.68 | 31.61 | 0.98× | 0.64× | 6/12 | 1/12 |
| mix-high | 16.87 | 12.28 | 17.51 | 0.97× | 0.66× | 4/12 | 0/12 |
| distinct-one | 22.53 | 26.77 | 22.42 | 0.99× | 1.18× | 6/12 | 11/12 |

[marker47-a](marker47-a.csv) · [marker47-b](marker47-b.csv)

