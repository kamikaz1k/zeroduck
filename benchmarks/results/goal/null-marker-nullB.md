### null-marker versus composite-offsets and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | composite-offsets | DuckDB | Candidate | vs composite-offsets | vs DuckDB | Wins vs composite-offsets | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| distinct-one | 22.77 | 27.41 | 22.77 | 0.98× | 1.19× | 3/6 | 5/6 |
| mix-high | 16.87 | 10.87 | 16.70 | 0.99× | 0.65× | 2/6 | 0/6 |
| composite-wide | 28.76 | 20.00 | 31.61 | 0.86× | 0.65× | 1/6 | 1/6 |
| report-Q15-100 | 350.98 | 565.32 | 354.94 | 0.98× | 1.54× | 2/6 | 5/6 |
| users8 | 10.48 | 24.24 | 9.16 | 1.14× | 2.76× | 5/6 | 6/6 |
| distinct-hot | 8.98 | 16.18 | 8.98 | 1.00× | 1.79× | 3/6 | 6/6 |
| distinct-sparse | 5.84 | 6.17 | 5.73 | 1.01× | 1.11× | 3/6 | 4/6 |
| distinct-wide | 10.77 | 17.10 | 8.86 | 1.05× | 1.91× | 4/6 | 6/6 |
| pairs-refresh | 23.57 | 32.49 | 24.04 | 0.97× | 1.35× | 2/6 | 6/6 |
| pairs-counter | 17.34 | 34.16 | 16.74 | 1.00× | 1.98× | 3/6 | 6/6 |
| pairs-engine | 21.41 | 34.53 | 19.45 | 1.02× | 1.75× | 3/6 | 6/6 |
| pairs-regions | 21.29 | 16.23 | 21.34 | 1.02× | 0.78× | 5/6 | 0/6 |
| pairs-quantity | 571.67 | 513.35 | 575.42 | 1.00× | 0.93× | 3/6 | 2/6 |
| pairs-taxi | 159.81 | 90.01 | 161.48 | 0.98× | 0.55× | 2/6 | 0/6 |
| pairs-shuffled | 21.01 | 27.15 | 21.21 | 1.00× | 1.31× | 2/6 | 6/6 |
| pairs-runs | 7.30 | 15.48 | 7.15 | 1.04× | 2.20× | 4/6 | 6/6 |
| report-Q14-8 | 48.74 | 71.43 | 44.12 | 1.11× | 1.64× | 6/6 | 6/6 |
| report-Q11-8 | 8.76 | 13.06 | 8.56 | 0.99× | 1.53× | 3/6 | 6/6 |
| report-Q9-8 | 25.04 | 33.98 | 24.68 | 1.02× | 1.41× | 5/6 | 6/6 |
| report-Q14-100 | 411.95 | 864.52 | 389.52 | 1.09× | 2.41× | 3/6 | 6/6 |
| report-Q11-100 | 57.04 | 112.16 | 61.59 | 1.02× | 2.03× | 3/6 | 6/6 |
| report-Q9-100 | 205.49 | 377.04 | 202.86 | 1.01× | 1.88× | 4/6 | 6/6 |

[marker47-b](marker47-b.csv)

