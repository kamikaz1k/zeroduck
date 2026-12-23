### id-full versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 468.60 | 988.23 | 490.08 | 1.02× | 2.10× | 6/12 | 11/12 |
| report-Q11-100 | 50.90 | 128.44 | 45.97 | 1.13× | 2.77× | 10/12 | 12/12 |
| report-Q15-100 | 362.66 | 595.30 | 362.23 | 1.03× | 1.69× | 7/12 | 12/12 |
| report-Q14-8 | 42.86 | 74.17 | 42.11 | 1.00× | 1.73× | 6/12 | 12/12 |
| report-Q11-8 | 10.17 | 14.64 | 9.11 | 1.08× | 1.71× | 11/12 | 12/12 |
| report-Q9-8 | 23.06 | 31.91 | 23.27 | 0.99× | 1.36× | 4/12 | 12/12 |
| degree-single | 18.01 | 16.39 | 17.38 | 1.05× | 0.97× | 7/12 | 5/12 |
| degree-paired | 18.98 | 20.17 | 19.24 | 1.01× | 1.04× | 7/12 | 7/12 |
| degree-unique | 23.34 | 31.73 | 24.20 | 0.95× | 1.21× | 5/12 | 10/12 |
| degree-common | 12.71 | 15.87 | 12.58 | 1.03× | 1.31× | 6/12 | 12/12 |
| distinct-one | 21.88 | 26.59 | 21.35 | 1.03× | 1.24× | 8/12 | 12/12 |
| distinct-sparse | 6.45 | 6.60 | 6.12 | 1.07× | 1.12× | 9/12 | 9/12 |
| distinct-hot | 9.04 | 18.10 | 8.83 | 1.01× | 1.97× | 6/12 | 12/12 |
| distinct-wide | 8.54 | 18.40 | 10.46 | 0.88× | 1.74× | 4/12 | 12/12 |
| pairs-taxi | 169.61 | 120.84 | 192.31 | 0.90× | 0.54× | 4/12 | 1/12 |
| pairs-shuffled | 20.08 | 27.93 | 19.84 | 1.01× | 1.40× | 10/12 | 12/12 |
| mix-high | 14.75 | 10.89 | 14.71 | 1.01× | 0.74× | 7/12 | 0/12 |
| mix-low | 15.51 | 11.38 | 16.02 | 1.00× | 0.70× | 6/12 | 0/12 |
| report-Q15-8 | 46.02 | 60.37 | 45.61 | 1.02× | 1.31× | 7/12 | 12/12 |
| Q37 URL ranking | 27.58 | 55.31 | 27.13 | 1.04× | 2.07× | 11/12 | 12/12 |
| mix-dense | 10.61 | 5.64 | 10.53 | 0.99× | 0.54× | 6/12 | 0/12 |
| mix-long | 16.04 | 17.38 | 15.70 | 1.00× | 1.06× | 5/12 | 8/12 |
| mix-both | 15.42 | 10.09 | 15.32 | 0.99× | 0.65× | 6/12 | 0/12 |
| mix-many | 18.15 | 12.47 | 18.75 | 1.04× | 0.67× | 8/12 | 0/12 |
| composite-one | 19.87 | 18.05 | 18.70 | 0.99× | 0.92× | 6/12 | 4/12 |
| composite-wide | 24.91 | 17.89 | 25.40 | 1.02× | 0.69× | 7/12 | 0/12 |
| composite-sparse | 5.05 | 5.87 | 4.97 | 1.00× | 1.16× | 6/12 | 12/12 |
| composite-hot | 5.64 | 7.21 | 5.67 | 0.96× | 1.30× | 5/12 | 11/12 |

[byteid48-a](byteid48-a.csv)

