### claim-base versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 405.74 | 637.24 | 391.49 | 1.01× | 1.60× | 6/12 | 11/12 |
| report-Q15-8 | 47.47 | 56.76 | 48.06 | 0.98× | 1.18× | 4/12 | 11/12 |
| mix-high | 19.39 | 13.37 | 21.09 | 1.02× | 0.62× | 7/12 | 0/12 |
| mix-dense | 10.59 | 5.66 | 11.49 | 0.94× | 0.51× | 3/12 | 0/12 |
| mix-low | 22.54 | 16.62 | 30.55 | 0.84× | 0.59× | 4/12 | 0/12 |
| mix-long | 16.43 | 18.15 | 16.66 | 0.99× | 1.11× | 6/12 | 9/12 |
| mix-many | 19.36 | 12.77 | 18.86 | 1.01× | 0.64× | 8/12 | 0/12 |
| mix-both | 15.30 | 9.41 | 15.24 | 1.01× | 0.62× | 7/12 | 0/12 |
| composite-one | 19.26 | 19.61 | 20.36 | 0.92× | 0.96× | 3/12 | 4/12 |
| composite-sparse | 5.03 | 5.69 | 5.09 | 1.00× | 1.08× | 6/12 | 11/12 |
| composite-wide | 26.96 | 19.45 | 26.13 | 0.98× | 0.72× | 4/12 | 0/12 |
| composite-hot | 6.20 | 7.28 | 6.21 | 1.00× | 1.19× | 7/12 | 12/12 |
| Q6 distinct phrases | 317.23 | 481.81 | 261.31 | 1.15× | 1.70× | 9/12 | 12/12 |
| Q13 phrase ranking | 294.29 | 541.82 | 277.03 | 1.02× | 1.80× | 6/12 | 12/12 |
| report-Q14-100 | 403.09 | 1063.30 | 453.88 | 1.03× | 2.33× | 7/12 | 12/12 |
| report-Q11-100 | 52.47 | 143.01 | 52.96 | 0.98× | 2.49× | 4/12 | 12/12 |
| report-Q9-100 | 256.57 | 490.26 | 230.43 | 1.01× | 1.91× | 6/12 | 12/12 |
| Q37 URL ranking | 28.05 | 58.03 | 27.46 | 1.04× | 2.07× | 8/12 | 12/12 |
| Q38 Title ranking | 12.61 | 33.26 | 12.87 | 0.99× | 2.63× | 5/12 | 12/12 |
| self-many-group | 45.42 | 41.92 | 47.32 | 0.98× | 0.89× | 5/12 | 2/12 |
| exact-URL-8 | 146.91 | 165.59 | 120.97 | 1.10× | 1.32× | 8/12 | 10/12 |
| distinct-hot | 9.53 | 18.39 | 9.55 | 0.98× | 1.86× | 6/12 | 12/12 |
| pairs-runs | 7.54 | 16.77 | 7.72 | 0.99× | 2.10× | 6/12 | 12/12 |
| pairs-taxi | 182.00 | 102.52 | 192.02 | 0.96× | 0.56× | 3/12 | 0/12 |

[claim48-a](claim48-a.csv)

