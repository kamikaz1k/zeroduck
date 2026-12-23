### stream-runs versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 651.96 | 1512.46 | 766.22 | 0.98× | 2.14× | 6/12 | 12/12 |
| report-Q15-100 | 474.38 | 714.33 | 530.30 | 1.08× | 1.68× | 7/12 | 9/12 |
| Q6 distinct phrases | 309.26 | 553.42 | 422.94 | 0.90× | 1.47× | 3/12 | 9/12 |
| Q13 phrase ranking | 317.59 | 534.13 | 418.37 | 0.78× | 1.35× | 2/12 | 10/12 |
| report-Q11-100 | 57.57 | 141.23 | 57.41 | 1.00× | 2.48× | 6/12 | 12/12 |
| report-Q14-8 | 50.25 | 95.28 | 46.58 | 1.06× | 1.94× | 8/12 | 12/12 |
| report-Q15-8 | 60.93 | 69.38 | 56.26 | 1.08× | 1.28× | 9/12 | 10/12 |
| mix-high | 21.66 | 13.46 | 17.07 | 1.11× | 0.67× | 7/12 | 1/12 |
| mix-dense | 13.10 | 7.04 | 15.33 | 0.91× | 0.48× | 3/12 | 0/12 |
| mix-low | 18.04 | 11.74 | 16.28 | 1.02× | 0.71× | 8/12 | 0/12 |
| mix-long | 20.81 | 20.11 | 18.76 | 1.09× | 1.07× | 8/12 | 7/12 |
| mix-many | 18.22 | 13.44 | 18.58 | 1.01× | 0.73× | 7/12 | 1/12 |
| mix-both | 16.56 | 11.39 | 17.38 | 0.97× | 0.65× | 4/12 | 0/12 |
| composite-sparse | 6.27 | 7.02 | 6.44 | 0.97× | 1.11× | 5/12 | 9/12 |
| composite-one | 20.71 | 19.11 | 21.30 | 0.99× | 0.84× | 5/12 | 2/12 |
| composite-hot | 7.03 | 8.42 | 7.02 | 0.96× | 1.21× | 5/12 | 11/12 |
| composite-wide | 35.50 | 20.28 | 30.40 | 1.23× | 0.70× | 8/12 | 0/12 |
| distinct-one | 23.96 | 30.88 | 23.83 | 0.99× | 1.26× | 5/12 | 12/12 |
| distinct-wide | 10.95 | 20.94 | 12.94 | 0.93× | 1.63× | 4/12 | 12/12 |
| distinct-hot | 10.30 | 20.08 | 10.02 | 0.94× | 1.86× | 5/12 | 12/12 |
| distinct-sparse | 6.70 | 8.39 | 6.76 | 0.92× | 1.04× | 2/12 | 7/12 |
| self-many-exact | 36.77 | 52.14 | 38.64 | 0.98× | 1.28× | 6/12 | 11/12 |
| self-many-group | 50.95 | 48.10 | 53.45 | 0.97× | 0.89× | 4/12 | 3/12 |
| self-hot-group | 14.69 | 20.77 | 14.92 | 0.98× | 1.40× | 4/12 | 12/12 |
| self-spread-group | 14.99 | 20.50 | 14.84 | 0.98× | 1.38× | 6/12 | 12/12 |
| exact-URL-8 | 119.49 | 148.91 | 121.82 | 0.97× | 1.29× | 4/12 | 11/12 |
| exact-Title-8 | 141.15 | 213.47 | 152.11 | 0.93× | 1.30× | 3/12 | 8/12 |
| short-collisions-exact | 3.42 | 3.36 | 3.61 | 0.96× | 0.91× | 3/12 | 3/12 |

[stream48-a](stream48-a.csv)

