### log-dense versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| distinct-sparse | 7.24 | 7.12 | 7.10 | 1.01× | 0.99× | 5/10 | 4/10 |
| distinct-wide | 15.59 | 18.91 | 14.52 | 1.08× | 1.25× | 7/10 | 9/10 |
| distinct-one | 25.64 | 29.59 | 25.80 | 1.00× | 1.08× | 4/10 | 9/10 |
| distinct-hot | 10.28 | 19.41 | 10.55 | 0.99× | 1.94× | 5/10 | 10/10 |
| pairs-engine | 23.88 | 36.96 | 23.36 | 1.02× | 1.56× | 7/10 | 10/10 |
| pairs-counter | 18.88 | 33.06 | 18.90 | 1.00× | 1.74× | 5/10 | 10/10 |
| pairs-refresh | 27.29 | 36.04 | 27.11 | 1.02× | 1.35× | 7/10 | 10/10 |
| pairs-regions | 23.38 | 17.83 | 23.45 | 1.03× | 0.76× | 7/10 | 0/10 |
| pairs-taxi | 180.40 | 97.20 | 178.62 | 1.05× | 0.56× | 6/10 | 0/10 |
| pairs-shuffled | 21.81 | 32.90 | 22.32 | 0.99× | 1.42× | 5/10 | 9/10 |
| pairs-runs | 8.31 | 16.78 | 8.40 | 1.01× | 2.02× | 5/10 | 10/10 |
| report-Q14-8 | 53.14 | 81.25 | 55.09 | 0.99× | 1.50× | 3/10 | 10/10 |
| report-Q11-8 | 10.00 | 13.83 | 10.35 | 0.97× | 1.34× | 2/10 | 10/10 |
| report-Q9-8 | 29.48 | 33.23 | 28.67 | 1.02× | 1.16× | 7/10 | 10/10 |
| report-Q9-100 | 274.34 | 552.05 | 265.77 | 1.00× | 1.89× | 5/10 | 10/10 |

[dense46b](dense46b.csv)

