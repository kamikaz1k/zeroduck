### cycle-probe versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 246.36 | 507.06 | 255.37 | 0.98× | 1.94× | 19/40 | 38/40 |
| report-Q11-100 | 59.11 | 144.62 | 54.54 | 1.00× | 2.39× | 19/40 | 40/40 |
| report-Q14-100 | 462.55 | 1001.19 | 457.84 | 0.98× | 2.21× | 17/40 | 39/40 |
| report-Q9-8 | 30.47 | 38.40 | 29.88 | 1.02× | 1.29× | 27/40 | 39/40 |
| report-Q11-8 | 10.50 | 14.75 | 10.50 | 0.97× | 1.37× | 16/40 | 37/40 |
| report-Q14-8 | 51.74 | 97.68 | 50.34 | 1.03× | 1.75× | 22/40 | 39/40 |
| pairs-runs | 8.20 | 19.07 | 8.16 | 1.00× | 2.25× | 19/40 | 39/40 |
| pairs-shuffled | 24.59 | 33.80 | 22.91 | 1.07× | 1.46× | 28/40 | 35/40 |
| pairs-taxi | 202.17 | 110.52 | 95.27 | 2.08× | 1.17× | 40/40 | 33/40 |
| pairs-quantity | 670.17 | 676.12 | 746.98 | 0.95× | 0.93× | 16/40 | 18/40 |
| pairs-regions | 23.16 | 18.96 | 19.35 | 1.20× | 0.98× | 38/40 | 18/40 |
| pairs-engine | 25.75 | 43.89 | 22.96 | 1.06× | 1.86× | 25/40 | 40/40 |
| pairs-counter | 19.06 | 41.06 | 19.43 | 0.96× | 2.08× | 16/40 | 39/40 |
| pairs-refresh | 29.14 | 39.29 | 23.11 | 1.24× | 1.71× | 37/40 | 39/40 |
| distinct-wide | 12.09 | 20.45 | 12.64 | 0.99× | 1.93× | 20/40 | 40/40 |
| distinct-sparse | 7.38 | 7.74 | 7.69 | 1.01× | 1.13× | 20/40 | 24/40 |
| distinct-hot | 11.02 | 21.86 | 11.23 | 0.99× | 1.91× | 19/40 | 38/40 |
| users8 | 10.35 | 27.80 | 10.19 | 1.02× | 2.69× | 23/40 | 40/40 |
| distinct-one | 24.41 | 30.71 | 24.10 | 1.02× | 1.26× | 25/40 | 38/40 |
| report-Q15-8 | 55.68 | 73.77 | 56.17 | 1.00× | 1.36× | 20/40 | 36/40 |
| degree-single | 17.93 | 19.15 | 18.54 | 0.97× | 1.04× | 17/40 | 21/40 |
| degree-common | 13.95 | 19.56 | 13.52 | 1.00× | 1.43× | 20/40 | 38/40 |
| degree-unique | 23.22 | 28.40 | 24.03 | 1.00× | 1.27× | 20/40 | 38/40 |

[cycle48-a](cycle48-a.csv) · [cycle48-b](cycle48-b.csv)

