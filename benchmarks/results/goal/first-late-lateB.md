### first-late versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q37 URL ranking | 26.03 | 55.84 | 25.91 | 1.01× | 2.13× | 11/20 | 20/20 |
| report-Q15-8 | 55.74 | 78.91 | 58.38 | 1.03× | 1.41× | 12/20 | 18/20 |
| mix-low | 16.80 | 11.56 | 16.57 | 1.01× | 0.64× | 11/20 | 1/20 |
| mix-high | 16.76 | 12.39 | 18.23 | 1.05× | 0.68× | 12/20 | 2/20 |
| pairs-shuffled | 32.46 | 40.35 | 27.73 | 1.11× | 1.48× | 15/20 | 18/20 |
| pairs-taxi | 175.09 | 108.14 | 172.36 | 1.01× | 0.60× | 12/20 | 0/20 |
| distinct-wide | 12.47 | 22.26 | 13.31 | 0.90× | 1.73× | 8/20 | 18/20 |
| distinct-hot | 9.36 | 19.50 | 9.88 | 0.96× | 1.87× | 7/20 | 20/20 |
| distinct-sparse | 6.16 | 7.08 | 6.19 | 0.96× | 1.08× | 8/20 | 13/20 |
| distinct-one | 22.93 | 29.00 | 23.28 | 1.02× | 1.24× | 11/20 | 18/20 |
| degree-common | 12.83 | 17.59 | 12.77 | 0.98× | 1.35× | 10/20 | 20/20 |
| degree-unique | 23.35 | 28.48 | 24.21 | 0.95× | 1.12× | 6/20 | 18/20 |
| degree-paired | 19.45 | 21.69 | 19.81 | 0.95× | 1.10× | 8/20 | 13/20 |
| degree-single | 17.67 | 17.36 | 16.16 | 1.12× | 1.09× | 18/20 | 16/20 |
| report-Q9-8 | 28.87 | 39.22 | 29.08 | 0.99× | 1.32× | 10/20 | 20/20 |
| report-Q11-8 | 9.85 | 13.63 | 10.38 | 0.97× | 1.39× | 5/20 | 19/20 |
| report-Q14-8 | 48.81 | 94.03 | 47.95 | 1.06× | 1.92× | 15/20 | 20/20 |
| report-Q9-100 | 243.39 | 499.54 | 256.26 | 0.94× | 1.88× | 9/20 | 19/20 |
| report-Q11-100 | 51.81 | 118.41 | 50.99 | 1.00× | 2.30× | 9/20 | 20/20 |
| report-Q14-100 | 579.31 | 1775.36 | 600.26 | 0.91× | 2.57× | 8/20 | 20/20 |

[late48-b](late48-b.csv)

