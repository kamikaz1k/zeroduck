### claim-base versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-taxi | 202.59 | 118.85 | 200.69 | 0.97× | 0.58× | 5/12 | 1/12 |
| pairs-runs | 7.98 | 18.45 | 7.96 | 1.00× | 2.29× | 7/12 | 12/12 |
| distinct-hot | 11.22 | 22.62 | 12.04 | 1.00× | 1.98× | 5/12 | 12/12 |
| exact-URL-8 | 109.71 | 148.50 | 116.60 | 0.96× | 1.30× | 4/12 | 12/12 |
| self-many-group | 54.29 | 59.74 | 54.88 | 1.01× | 0.94× | 7/12 | 5/12 |
| Q38 Title ranking | 13.17 | 34.63 | 13.01 | 1.02× | 2.67× | 7/12 | 12/12 |
| Q37 URL ranking | 28.15 | 58.95 | 27.28 | 1.01× | 2.10× | 7/12 | 12/12 |
| report-Q9-100 | 240.14 | 467.39 | 250.38 | 0.97× | 1.81× | 5/12 | 11/12 |
| report-Q11-100 | 49.71 | 128.20 | 49.41 | 0.99× | 2.47× | 6/12 | 12/12 |
| report-Q14-100 | 453.02 | 1180.93 | 521.83 | 0.97× | 2.22× | 6/12 | 11/12 |
| Q13 phrase ranking | 278.58 | 445.30 | 281.06 | 1.07× | 1.59× | 7/12 | 12/12 |
| Q6 distinct phrases | 254.17 | 426.30 | 276.56 | 0.97× | 1.63× | 5/12 | 12/12 |
| composite-hot | 7.20 | 8.04 | 6.99 | 1.03× | 1.20× | 11/12 | 11/12 |
| composite-wide | 26.30 | 18.27 | 25.47 | 0.99× | 0.71× | 5/12 | 2/12 |
| composite-sparse | 6.03 | 6.94 | 5.73 | 1.03× | 1.23× | 7/12 | 10/12 |
| composite-one | 22.45 | 24.91 | 23.44 | 1.04× | 0.97× | 7/12 | 6/12 |
| mix-both | 20.23 | 13.46 | 20.24 | 1.03× | 0.64× | 7/12 | 2/12 |
| mix-many | 19.28 | 12.72 | 19.71 | 1.04× | 0.67× | 7/12 | 0/12 |
| mix-long | 17.34 | 18.11 | 17.93 | 1.01× | 1.07× | 8/12 | 7/12 |
| mix-low | 17.44 | 11.11 | 15.70 | 1.08× | 0.69× | 10/12 | 1/12 |
| mix-dense | 10.63 | 5.28 | 10.56 | 1.00× | 0.51× | 6/12 | 0/12 |
| mix-high | 16.54 | 10.70 | 16.91 | 1.01× | 0.64× | 7/12 | 1/12 |
| report-Q15-8 | 50.35 | 59.36 | 49.98 | 1.00× | 1.16× | 6/12 | 11/12 |
| report-Q15-100 | 393.14 | 639.84 | 366.50 | 1.07× | 1.75× | 8/12 | 11/12 |

[claim48-b](claim48-b.csv)

