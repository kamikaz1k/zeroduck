### active-cache versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 246.36 | 507.06 | 252.25 | 1.00× | 1.98× | 20/40 | 36/40 |
| report-Q11-100 | 59.11 | 144.62 | 57.19 | 0.99× | 2.33× | 18/40 | 40/40 |
| report-Q14-100 | 462.55 | 1001.19 | 469.63 | 0.93× | 2.23× | 14/40 | 39/40 |
| report-Q9-8 | 30.47 | 38.40 | 28.19 | 1.02× | 1.33× | 25/40 | 39/40 |
| report-Q11-8 | 10.50 | 14.75 | 10.67 | 1.01× | 1.39× | 20/40 | 36/40 |
| report-Q14-8 | 51.74 | 97.68 | 51.82 | 1.01× | 1.73× | 20/40 | 39/40 |
| pairs-runs | 8.20 | 19.07 | 8.32 | 0.98× | 2.26× | 17/40 | 39/40 |
| pairs-shuffled | 24.59 | 33.80 | 21.38 | 1.12× | 1.57× | 32/40 | 36/40 |
| pairs-taxi | 202.17 | 110.52 | 92.55 | 2.17× | 1.16× | 39/40 | 33/40 |
| pairs-quantity | 670.17 | 676.12 | 679.65 | 0.99× | 0.99× | 18/40 | 18/40 |
| pairs-regions | 23.16 | 18.96 | 19.52 | 1.19× | 0.96× | 38/40 | 14/40 |
| pairs-engine | 25.75 | 43.89 | 22.36 | 1.09× | 1.94× | 29/40 | 40/40 |
| pairs-counter | 19.06 | 41.06 | 19.86 | 0.95× | 2.08× | 18/40 | 39/40 |
| pairs-refresh | 29.14 | 39.29 | 23.94 | 1.21× | 1.62× | 36/40 | 40/40 |
| distinct-wide | 12.09 | 20.45 | 12.16 | 0.99× | 1.93× | 18/40 | 40/40 |
| distinct-sparse | 7.38 | 7.74 | 7.23 | 0.96× | 1.06× | 18/40 | 24/40 |
| distinct-hot | 11.02 | 21.86 | 10.80 | 0.98× | 1.99× | 18/40 | 40/40 |
| users8 | 10.35 | 27.80 | 10.48 | 0.98× | 2.59× | 18/40 | 40/40 |
| distinct-one | 24.41 | 30.71 | 24.40 | 0.99× | 1.21× | 14/40 | 37/40 |
| report-Q15-8 | 55.68 | 73.77 | 54.09 | 1.03× | 1.30× | 23/40 | 36/40 |
| degree-single | 17.93 | 19.15 | 18.40 | 0.97× | 1.06× | 15/40 | 27/40 |
| degree-common | 13.95 | 19.56 | 14.37 | 0.99× | 1.39× | 20/40 | 38/40 |
| degree-unique | 23.22 | 28.40 | 22.67 | 1.01× | 1.24× | 21/40 | 36/40 |

[cycle48-a](cycle48-a.csv) · [cycle48-b](cycle48-b.csv)

