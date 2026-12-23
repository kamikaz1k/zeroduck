### direct-index-next versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 227.89 | 436.55 | 207.91 | 1.08× | 2.05× | 28/40 | 38/40 |
| report-Q11-100 | 52.73 | 126.21 | 52.70 | 1.00× | 2.43× | 22/40 | 40/40 |
| report-Q14-100 | 414.17 | 965.37 | 365.32 | 1.16× | 2.48× | 30/40 | 39/40 |
| report-Q15-100 | 375.26 | 621.50 | 346.48 | 1.05× | 1.67× | 24/40 | 37/40 |
| report-Q9-8 | 26.95 | 34.28 | 25.85 | 1.01× | 1.28× | 23/40 | 39/40 |
| report-Q11-8 | 11.38 | 15.73 | 10.64 | 1.06× | 1.50× | 28/40 | 39/40 |
| report-Q14-8 | 45.73 | 76.62 | 44.58 | 1.03× | 1.72× | 30/40 | 40/40 |
| report-Q15-8 | 48.95 | 60.67 | 47.51 | 1.04× | 1.28× | 29/40 | 39/40 |
| mix-high | 16.01 | 11.51 | 15.87 | 1.00× | 0.71× | 20/40 | 1/40 |
| mix-low | 16.40 | 12.58 | 16.60 | 1.00× | 0.74× | 21/40 | 3/40 |
| mix-dense | 11.12 | 5.97 | 11.31 | 0.96× | 0.53× | 18/40 | 0/40 |
| mix-long | 18.27 | 18.80 | 18.80 | 0.98× | 0.85× | 19/40 | 14/40 |
| mix-many | 19.51 | 13.47 | 19.43 | 0.96× | 0.68× | 18/40 | 3/40 |
| mix-both | 15.25 | 10.93 | 15.68 | 0.98× | 0.67× | 17/40 | 1/40 |
| composite-one | 20.42 | 19.75 | 21.26 | 0.96× | 0.96× | 10/40 | 16/40 |
| composite-sparse | 5.39 | 6.43 | 5.51 | 0.97× | 1.11× | 15/40 | 33/40 |
| composite-hot | 6.07 | 7.56 | 6.09 | 0.98× | 1.21× | 16/40 | 40/40 |
| composite-wide | 25.66 | 18.25 | 24.93 | 1.02× | 0.71× | 24/40 | 1/40 |
| distinct-one | 24.30 | 30.40 | 23.94 | 1.01× | 1.26× | 21/40 | 39/40 |
| distinct-wide | 9.65 | 17.42 | 8.63 | 1.05× | 2.02× | 25/40 | 40/40 |
| distinct-hot | 9.46 | 18.52 | 8.83 | 1.06× | 2.06× | 30/40 | 40/40 |
| distinct-sparse | 5.64 | 6.38 | 5.76 | 1.00× | 1.11× | 19/40 | 34/40 |
| pairs-runs | 7.74 | 16.75 | 7.50 | 1.03× | 2.21× | 25/40 | 40/40 |
| pairs-shuffled | 21.45 | 29.90 | 19.38 | 1.10× | 1.50× | 35/40 | 40/40 |
| pairs-taxi | 173.13 | 103.41 | 164.74 | 1.03× | 0.59× | 22/40 | 1/40 |
| pairs-quantity | 573.74 | 546.02 | 598.77 | 1.00× | 0.91× | 20/40 | 13/40 |
| pairs-regions | 21.50 | 17.24 | 20.22 | 1.07× | 0.85× | 33/40 | 6/40 |
| pairs-engine | 20.33 | 36.58 | 19.42 | 1.04× | 1.91× | 27/40 | 40/40 |
| pairs-counter | 16.33 | 33.59 | 16.48 | 1.00× | 2.00× | 20/40 | 38/40 |
| pairs-refresh | 25.78 | 36.36 | 23.61 | 1.05× | 1.46× | 29/40 | 33/40 |
| Q6 distinct phrases | 263.14 | 435.68 | 249.02 | 1.06× | 1.70× | 28/40 | 38/40 |
| Q13 phrase ranking | 271.36 | 452.90 | 250.86 | 1.06× | 1.77× | 28/40 | 39/40 |
| Q37 URL ranking | 26.21 | 55.37 | 26.36 | 1.00× | 2.11× | 21/40 | 39/40 |
| Q38 Title ranking | 13.77 | 36.12 | 13.75 | 1.00× | 2.63× | 21/40 | 39/40 |
| self-many-group | 51.76 | 49.48 | 54.30 | 0.96× | 0.93× | 16/40 | 12/40 |
| self-spread-group | 12.88 | 20.98 | 13.68 | 0.95× | 1.45× | 10/40 | 39/40 |
| short-collisions-exact | 2.77 | 3.56 | 2.72 | 1.01× | 1.19× | 21/40 | 32/40 |

[combined48-a](combined48-a.csv) · [combined48-b](combined48-b.csv)

