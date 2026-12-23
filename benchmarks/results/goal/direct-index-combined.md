### direct-index versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 227.89 | 436.55 | 200.52 | 1.14× | 2.14× | 33/40 | 39/40 |
| report-Q11-100 | 52.73 | 126.21 | 52.06 | 1.01× | 2.38× | 23/40 | 40/40 |
| report-Q14-100 | 414.17 | 965.37 | 386.38 | 1.06× | 2.38× | 31/40 | 40/40 |
| report-Q15-100 | 375.26 | 621.50 | 354.57 | 1.05× | 1.71× | 26/40 | 40/40 |
| report-Q9-8 | 26.95 | 34.28 | 25.57 | 1.03× | 1.30× | 26/40 | 37/40 |
| report-Q11-8 | 11.38 | 15.73 | 12.03 | 0.97× | 1.42× | 15/40 | 36/40 |
| report-Q14-8 | 45.73 | 76.62 | 44.25 | 1.04× | 1.74× | 31/40 | 40/40 |
| report-Q15-8 | 48.95 | 60.67 | 47.37 | 1.04× | 1.26× | 28/40 | 39/40 |
| mix-high | 16.01 | 11.51 | 16.05 | 1.02× | 0.72× | 24/40 | 1/40 |
| mix-low | 16.40 | 12.58 | 16.64 | 1.01× | 0.76× | 21/40 | 2/40 |
| mix-dense | 11.12 | 5.97 | 11.20 | 0.98× | 0.53× | 15/40 | 0/40 |
| mix-long | 18.27 | 18.80 | 20.78 | 0.88× | 0.83× | 15/40 | 12/40 |
| mix-many | 19.51 | 13.47 | 19.60 | 0.98× | 0.68× | 18/40 | 3/40 |
| mix-both | 15.25 | 10.93 | 15.47 | 1.00× | 0.68× | 19/40 | 1/40 |
| composite-one | 20.42 | 19.75 | 19.93 | 0.98× | 1.01× | 17/40 | 21/40 |
| composite-sparse | 5.39 | 6.43 | 5.34 | 1.04× | 1.19× | 27/40 | 35/40 |
| composite-hot | 6.07 | 7.56 | 6.20 | 1.00× | 1.25× | 21/40 | 36/40 |
| composite-wide | 25.66 | 18.25 | 25.35 | 0.98× | 0.71× | 18/40 | 0/40 |
| distinct-one | 24.30 | 30.40 | 23.40 | 1.02× | 1.28× | 24/40 | 39/40 |
| distinct-wide | 9.65 | 17.42 | 8.96 | 1.01× | 1.95× | 21/40 | 40/40 |
| distinct-hot | 9.46 | 18.52 | 8.73 | 1.10× | 2.06× | 36/40 | 40/40 |
| distinct-sparse | 5.64 | 6.38 | 5.75 | 0.98× | 1.12× | 19/40 | 39/40 |
| pairs-runs | 7.74 | 16.75 | 7.40 | 1.03× | 2.22× | 26/40 | 40/40 |
| pairs-shuffled | 21.45 | 29.90 | 20.11 | 1.07× | 1.46× | 32/40 | 38/40 |
| pairs-taxi | 173.13 | 103.41 | 166.98 | 1.02× | 0.59× | 21/40 | 1/40 |
| pairs-quantity | 573.74 | 546.02 | 548.97 | 1.01× | 0.94× | 21/40 | 18/40 |
| pairs-regions | 21.50 | 17.24 | 20.48 | 1.05× | 0.83× | 31/40 | 4/40 |
| pairs-engine | 20.33 | 36.58 | 19.25 | 1.06× | 1.90× | 29/40 | 40/40 |
| pairs-counter | 16.33 | 33.59 | 15.58 | 1.03× | 2.06× | 28/40 | 40/40 |
| pairs-refresh | 25.78 | 36.36 | 24.51 | 1.05× | 1.39× | 29/40 | 37/40 |
| Q6 distinct phrases | 263.14 | 435.68 | 263.21 | 1.00× | 1.66× | 20/40 | 39/40 |
| Q13 phrase ranking | 271.36 | 452.90 | 283.83 | 1.01× | 1.57× | 20/40 | 39/40 |
| Q37 URL ranking | 26.21 | 55.37 | 26.21 | 1.00× | 2.10× | 19/40 | 40/40 |
| Q38 Title ranking | 13.77 | 36.12 | 14.22 | 0.98× | 2.52× | 14/40 | 40/40 |
| self-many-group | 51.76 | 49.48 | 52.14 | 0.97× | 0.95× | 18/40 | 12/40 |
| self-spread-group | 12.88 | 20.98 | 13.14 | 0.99× | 1.49× | 17/40 | 38/40 |
| short-collisions-exact | 2.77 | 3.56 | 2.87 | 1.03× | 1.20× | 24/40 | 33/40 |

[combined48-a](combined48-a.csv) · [combined48-b](combined48-b.csv)

