### direct-next versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 490.77 | 1076.09 | 419.03 | 1.16× | 2.50× | 17/20 | 19/20 |
| report-Q15-100 | 408.33 | 693.48 | 360.52 | 1.14× | 1.78× | 15/20 | 19/20 |
| Q6 distinct phrases | 278.00 | 452.42 | 250.67 | 0.99× | 1.60× | 9/20 | 19/20 |
| Q13 phrase ranking | 283.81 | 424.17 | 264.01 | 1.09× | 1.64× | 13/20 | 19/20 |
| report-Q11-100 | 54.20 | 138.60 | 60.57 | 0.97× | 2.48× | 7/20 | 19/20 |
| report-Q14-8 | 47.05 | 80.08 | 46.18 | 1.03× | 1.68× | 13/20 | 19/20 |
| report-Q15-8 | 49.11 | 60.46 | 47.36 | 1.04× | 1.24× | 16/20 | 19/20 |
| phrases8 | 29.18 | 40.14 | 29.75 | 1.00× | 1.30× | 8/20 | 18/20 |
| top8 | 33.59 | 44.06 | 34.19 | 1.00× | 1.26× | 11/20 | 19/20 |
| Q37 URL ranking | 29.15 | 63.57 | 29.14 | 0.99× | 2.14× | 9/20 | 20/20 |
| Q38 Title ranking | 13.11 | 34.58 | 12.91 | 1.03× | 2.67× | 14/20 | 20/20 |
| exact-URL-8 | 110.18 | 166.79 | 116.88 | 1.00× | 1.39× | 11/20 | 17/20 |
| exact-Title-8 | 137.53 | 195.10 | 157.31 | 0.90× | 1.31× | 7/20 | 18/20 |
| short-collisions-exact | 3.98 | 4.05 | 4.06 | 1.02× | 1.01× | 11/20 | 10/20 |
| mix-high | 17.30 | 12.37 | 18.97 | 0.98× | 0.66× | 9/20 | 1/20 |
| mix-low | 19.04 | 12.88 | 18.60 | 0.92× | 0.68× | 9/20 | 2/20 |
| mix-many | 19.92 | 14.41 | 19.85 | 1.02× | 0.64× | 11/20 | 0/20 |
| composite-one | 19.11 | 18.07 | 18.96 | 1.00× | 0.95× | 10/20 | 5/20 |
| composite-hot | 6.05 | 7.49 | 6.09 | 0.99× | 1.19× | 8/20 | 18/20 |
| composite-wide | 27.32 | 19.43 | 26.04 | 1.06× | 0.75× | 13/20 | 2/20 |
| distinct-one | 22.34 | 28.31 | 23.03 | 1.00× | 1.21× | 10/20 | 19/20 |
| distinct-wide | 10.50 | 18.64 | 10.67 | 1.01× | 1.78× | 10/20 | 19/20 |
| distinct-hot | 9.36 | 19.01 | 9.64 | 0.99× | 1.96× | 9/20 | 20/20 |
| distinct-sparse | 5.78 | 6.53 | 5.89 | 1.01× | 1.08× | 11/20 | 16/20 |
| self-many-exact | 27.97 | 38.06 | 30.59 | 0.95× | 1.27× | 6/20 | 19/20 |
| self-many-group | 48.17 | 44.68 | 48.82 | 1.00× | 0.92× | 10/20 | 5/20 |
| self-hot-group | 13.59 | 20.51 | 14.33 | 0.95× | 1.42× | 5/20 | 20/20 |
| self-spread-group | 15.92 | 24.14 | 16.14 | 0.93× | 1.52× | 7/20 | 19/20 |
| self-dict-group | 4.08 | 6.83 | 4.35 | 1.00× | 1.54× | 10/20 | 20/20 |
| large-4-exact | 54.95 | 41.40 | 59.78 | 0.99× | 0.71× | 8/20 | 1/20 |
| large-8-exact | 127.04 | 80.21 | 110.57 | 1.17× | 0.73× | 17/20 | 1/20 |
| large-17-group | 401.97 | 243.42 | 347.08 | 1.12× | 0.65× | 16/20 | 4/20 |
| large-27-exact | 832.38 | 373.42 | 805.09 | 1.04× | 0.44× | 14/20 | 2/20 |

[offsets48-a](offsets48-a.csv)

