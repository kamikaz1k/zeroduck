### offset-four versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| degree-common | 11.99 | 15.93 | 12.69 | 0.99× | 1.39× | 5/12 | 12/12 |
| degree-single | 17.98 | 17.81 | 17.99 | 0.96× | 0.96× | 4/12 | 5/12 |
| short-collisions-exact | 2.60 | 3.25 | 2.57 | 0.99× | 1.16× | 6/12 | 10/12 |
| exact-Title-8 | 136.92 | 178.03 | 120.41 | 1.08× | 1.42× | 7/12 | 10/12 |
| exact-URL-8 | 113.67 | 144.20 | 105.40 | 1.07× | 1.33× | 10/12 | 12/12 |
| self-spread-group | 11.99 | 18.53 | 12.16 | 0.99× | 1.53× | 3/12 | 12/12 |
| self-hot-group | 13.17 | 20.54 | 13.27 | 0.98× | 1.52× | 5/12 | 12/12 |
| self-many-group | 44.10 | 41.49 | 44.82 | 0.99× | 0.90× | 5/12 | 1/12 |
| self-many-exact | 28.80 | 36.35 | 27.81 | 1.03× | 1.28× | 9/12 | 12/12 |
| distinct-sparse | 5.67 | 6.17 | 5.86 | 0.99× | 1.09× | 5/12 | 9/12 |
| distinct-hot | 9.32 | 17.85 | 8.98 | 1.04× | 1.99× | 9/12 | 11/12 |
| distinct-wide | 11.13 | 22.55 | 10.81 | 0.95× | 1.91× | 6/12 | 12/12 |
| distinct-one | 22.99 | 27.25 | 22.45 | 0.98× | 1.18× | 5/12 | 12/12 |
| composite-wide | 34.53 | 26.43 | 33.96 | 0.84× | 0.70× | 4/12 | 0/12 |
| composite-hot | 7.20 | 9.25 | 7.07 | 1.02× | 1.21× | 7/12 | 10/12 |
| composite-one | 18.99 | 17.92 | 18.91 | 0.99× | 0.97× | 5/12 | 4/12 |
| composite-sparse | 5.30 | 5.80 | 5.09 | 1.07× | 1.14× | 8/12 | 12/12 |
| mix-both | 14.79 | 9.66 | 15.18 | 0.98× | 0.63× | 5/12 | 0/12 |
| mix-many | 16.87 | 10.43 | 17.73 | 1.00× | 0.59× | 6/12 | 0/12 |
| mix-long | 18.09 | 17.34 | 19.31 | 0.96× | 0.95× | 4/12 | 2/12 |
| mix-low | 15.06 | 11.10 | 16.34 | 0.99× | 0.72× | 4/12 | 1/12 |
| mix-dense | 10.74 | 5.57 | 10.69 | 1.00× | 0.53× | 6/12 | 0/12 |
| mix-high | 16.06 | 10.54 | 15.80 | 0.99× | 0.65× | 6/12 | 0/12 |
| report-Q15-8 | 48.68 | 61.90 | 48.21 | 1.03× | 1.30× | 8/12 | 12/12 |
| report-Q14-8 | 44.91 | 77.20 | 44.91 | 1.00× | 1.67× | 6/12 | 12/12 |
| report-Q11-100 | 54.47 | 133.88 | 55.69 | 1.08× | 2.46× | 8/12 | 12/12 |
| Q13 phrase ranking | 276.24 | 438.17 | 264.64 | 1.04× | 1.63× | 7/12 | 11/12 |
| Q6 distinct phrases | 246.17 | 381.78 | 258.39 | 0.99× | 1.54× | 5/12 | 12/12 |
| report-Q15-100 | 359.91 | 626.77 | 376.60 | 0.96× | 1.73× | 4/12 | 11/12 |
| report-Q14-100 | 421.23 | 978.58 | 391.56 | 0.97× | 2.39× | 5/12 | 12/12 |

[offset48-b](offset48-b.csv)

