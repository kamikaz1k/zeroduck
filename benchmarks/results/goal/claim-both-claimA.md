### claim-both versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 405.74 | 637.24 | 499.98 | 0.90× | 1.39× | 3/12 | 10/12 |
| report-Q15-8 | 47.47 | 56.76 | 47.40 | 1.00× | 1.20× | 6/12 | 12/12 |
| mix-high | 19.39 | 13.37 | 18.43 | 0.99× | 0.65× | 6/12 | 1/12 |
| mix-dense | 10.59 | 5.66 | 11.10 | 0.96× | 0.50× | 5/12 | 0/12 |
| mix-low | 22.54 | 16.62 | 19.38 | 1.12× | 0.73× | 7/12 | 2/12 |
| mix-long | 16.43 | 18.15 | 16.87 | 0.98× | 1.06× | 5/12 | 7/12 |
| mix-many | 19.36 | 12.77 | 18.18 | 1.13× | 0.69× | 8/12 | 0/12 |
| mix-both | 15.30 | 9.41 | 14.73 | 1.06× | 0.65× | 11/12 | 0/12 |
| composite-one | 19.26 | 19.61 | 18.70 | 1.00× | 1.00× | 5/12 | 5/12 |
| composite-sparse | 5.03 | 5.69 | 5.25 | 0.95× | 1.07× | 3/12 | 9/12 |
| composite-wide | 26.96 | 19.45 | 25.74 | 1.04× | 0.72× | 8/12 | 0/12 |
| composite-hot | 6.20 | 7.28 | 6.25 | 1.07× | 1.23× | 7/12 | 12/12 |
| Q6 distinct phrases | 317.23 | 481.81 | 260.48 | 1.15× | 1.85× | 8/12 | 12/12 |
| Q13 phrase ranking | 294.29 | 541.82 | 260.25 | 0.99× | 1.72× | 6/12 | 10/12 |
| report-Q14-100 | 403.09 | 1063.30 | 476.47 | 0.96× | 2.09× | 5/12 | 12/12 |
| report-Q11-100 | 52.47 | 143.01 | 54.21 | 0.98× | 2.59× | 3/12 | 12/12 |
| report-Q9-100 | 256.57 | 490.26 | 295.22 | 0.88× | 1.84× | 3/12 | 9/12 |
| Q37 URL ranking | 28.05 | 58.03 | 27.50 | 1.03× | 2.10× | 11/12 | 12/12 |
| Q38 Title ranking | 12.61 | 33.26 | 12.91 | 0.98× | 2.58× | 4/12 | 12/12 |
| self-many-group | 45.42 | 41.92 | 44.44 | 1.04× | 0.95× | 10/12 | 2/12 |
| exact-URL-8 | 146.91 | 165.59 | 127.26 | 1.03× | 1.30× | 7/12 | 11/12 |
| distinct-hot | 9.53 | 18.39 | 9.80 | 0.98× | 1.96× | 4/12 | 12/12 |
| pairs-runs | 7.54 | 16.77 | 7.64 | 1.00× | 2.19× | 6/12 | 12/12 |
| pairs-taxi | 182.00 | 102.52 | 188.50 | 1.00× | 0.58× | 6/12 | 0/12 |

[claim48-a](claim48-a.csv)

