### stream-direct versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 227.89 | 436.55 | 227.16 | 1.00× | 1.96× | 21/40 | 38/40 |
| report-Q11-100 | 52.73 | 126.21 | 51.80 | 1.01× | 2.38× | 21/40 | 40/40 |
| report-Q14-100 | 414.17 | 965.37 | 399.35 | 1.01× | 2.39× | 21/40 | 39/40 |
| report-Q15-100 | 375.26 | 621.50 | 380.80 | 0.97× | 1.65× | 19/40 | 37/40 |
| report-Q9-8 | 26.95 | 34.28 | 26.63 | 0.98× | 1.22× | 17/40 | 34/40 |
| report-Q11-8 | 11.38 | 15.73 | 10.48 | 1.05× | 1.49× | 22/40 | 38/40 |
| report-Q14-8 | 45.73 | 76.62 | 43.72 | 1.04× | 1.74× | 32/40 | 39/40 |
| report-Q15-8 | 48.95 | 60.67 | 47.44 | 1.04× | 1.28× | 34/40 | 37/40 |
| mix-high | 16.01 | 11.51 | 15.80 | 1.02× | 0.73× | 24/40 | 1/40 |
| mix-low | 16.40 | 12.58 | 16.11 | 1.02× | 0.75× | 25/40 | 0/40 |
| mix-dense | 11.12 | 5.97 | 11.49 | 0.99× | 0.52× | 16/40 | 0/40 |
| mix-long | 18.27 | 18.80 | 18.12 | 0.99× | 0.90× | 19/40 | 16/40 |
| mix-many | 19.51 | 13.47 | 19.57 | 0.98× | 0.70× | 16/40 | 1/40 |
| mix-both | 15.25 | 10.93 | 15.40 | 1.00× | 0.70× | 20/40 | 2/40 |
| composite-one | 20.42 | 19.75 | 19.74 | 1.01× | 1.01× | 22/40 | 23/40 |
| composite-sparse | 5.39 | 6.43 | 5.44 | 0.99× | 1.15× | 19/40 | 34/40 |
| composite-hot | 6.07 | 7.56 | 5.98 | 0.99× | 1.20× | 18/40 | 38/40 |
| composite-wide | 25.66 | 18.25 | 25.05 | 1.01× | 0.70× | 24/40 | 0/40 |
| distinct-one | 24.30 | 30.40 | 23.58 | 1.00× | 1.25× | 20/40 | 36/40 |
| distinct-wide | 9.65 | 17.42 | 9.40 | 0.99× | 1.83× | 20/40 | 40/40 |
| distinct-hot | 9.46 | 18.52 | 9.32 | 1.01× | 1.99× | 22/40 | 40/40 |
| distinct-sparse | 5.64 | 6.38 | 5.60 | 1.02× | 1.12× | 23/40 | 33/40 |
| pairs-runs | 7.74 | 16.75 | 7.69 | 0.99× | 2.15× | 17/40 | 40/40 |
| pairs-shuffled | 21.45 | 29.90 | 21.18 | 1.00× | 1.39× | 18/40 | 38/40 |
| pairs-taxi | 173.13 | 103.41 | 172.02 | 1.01× | 0.57× | 23/40 | 2/40 |
| pairs-quantity | 573.74 | 546.02 | 596.96 | 0.96× | 0.90× | 17/40 | 17/40 |
| pairs-regions | 21.50 | 17.24 | 21.17 | 1.00× | 0.81× | 20/40 | 2/40 |
| pairs-engine | 20.33 | 36.58 | 20.79 | 1.00× | 1.74× | 18/40 | 40/40 |
| pairs-counter | 16.33 | 33.59 | 16.09 | 1.00× | 2.02× | 19/40 | 40/40 |
| pairs-refresh | 25.78 | 36.36 | 25.35 | 1.01× | 1.37× | 25/40 | 38/40 |
| Q6 distinct phrases | 263.14 | 435.68 | 265.50 | 1.01× | 1.62× | 21/40 | 38/40 |
| Q13 phrase ranking | 271.36 | 452.90 | 281.12 | 1.01× | 1.57× | 20/40 | 38/40 |
| Q37 URL ranking | 26.21 | 55.37 | 26.12 | 1.00× | 2.12× | 20/40 | 40/40 |
| Q38 Title ranking | 13.77 | 36.12 | 13.53 | 1.00× | 2.66× | 22/40 | 40/40 |
| self-many-group | 51.76 | 49.48 | 50.25 | 0.99× | 0.97× | 19/40 | 13/40 |
| self-spread-group | 12.88 | 20.98 | 13.12 | 0.98× | 1.50× | 16/40 | 40/40 |
| short-collisions-exact | 2.77 | 3.56 | 2.73 | 1.03× | 1.21× | 25/40 | 32/40 |

[combined48-a](combined48-a.csv) · [combined48-b](combined48-b.csv)

