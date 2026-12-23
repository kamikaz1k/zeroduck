### claim-both versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-taxi | 202.59 | 118.85 | 191.30 | 1.05× | 0.57× | 6/12 | 0/12 |
| pairs-runs | 7.98 | 18.45 | 7.64 | 1.00× | 2.36× | 6/12 | 12/12 |
| distinct-hot | 11.22 | 22.62 | 11.86 | 1.01× | 2.02× | 6/12 | 12/12 |
| exact-URL-8 | 109.71 | 148.50 | 118.25 | 0.95× | 1.31× | 3/12 | 10/12 |
| self-many-group | 54.29 | 59.74 | 56.54 | 1.01× | 0.96× | 6/12 | 5/12 |
| Q38 Title ranking | 13.17 | 34.63 | 13.29 | 1.01× | 2.60× | 8/12 | 12/12 |
| Q37 URL ranking | 28.15 | 58.95 | 28.28 | 1.01× | 2.08× | 7/12 | 12/12 |
| report-Q9-100 | 240.14 | 467.39 | 234.09 | 0.98× | 2.03× | 6/12 | 12/12 |
| report-Q11-100 | 49.71 | 128.20 | 51.48 | 0.95× | 2.39× | 3/12 | 12/12 |
| report-Q14-100 | 453.02 | 1180.93 | 399.09 | 1.06× | 2.31× | 9/12 | 12/12 |
| Q13 phrase ranking | 278.58 | 445.30 | 276.26 | 0.97× | 1.59× | 5/12 | 11/12 |
| Q6 distinct phrases | 254.17 | 426.30 | 260.22 | 0.99× | 1.53× | 6/12 | 12/12 |
| composite-hot | 7.20 | 8.04 | 7.52 | 1.01× | 1.12× | 6/12 | 10/12 |
| composite-wide | 26.30 | 18.27 | 25.54 | 1.02× | 0.74× | 8/12 | 3/12 |
| composite-sparse | 6.03 | 6.94 | 5.96 | 0.96× | 1.12× | 4/12 | 9/12 |
| composite-one | 22.45 | 24.91 | 20.68 | 1.01× | 0.98× | 7/12 | 6/12 |
| mix-both | 20.23 | 13.46 | 17.62 | 0.98× | 0.64× | 5/12 | 3/12 |
| mix-many | 19.28 | 12.72 | 17.91 | 1.13× | 0.65× | 8/12 | 0/12 |
| mix-long | 17.34 | 18.11 | 17.71 | 0.98× | 0.96× | 5/12 | 6/12 |
| mix-low | 17.44 | 11.11 | 16.80 | 1.00× | 0.68× | 6/12 | 1/12 |
| mix-dense | 10.63 | 5.28 | 10.47 | 1.03× | 0.50× | 9/12 | 0/12 |
| mix-high | 16.54 | 10.70 | 15.97 | 0.96× | 0.60× | 6/12 | 1/12 |
| report-Q15-8 | 50.35 | 59.36 | 50.38 | 1.01× | 1.20× | 7/12 | 12/12 |
| report-Q15-100 | 393.14 | 639.84 | 361.01 | 1.05× | 1.69× | 7/12 | 12/12 |

[claim48-b](claim48-b.csv)

