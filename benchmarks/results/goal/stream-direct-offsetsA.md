### stream-direct versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 490.77 | 1076.09 | 504.76 | 1.06× | 2.42× | 11/20 | 20/20 |
| report-Q15-100 | 408.33 | 693.48 | 422.48 | 1.01× | 1.70× | 10/20 | 19/20 |
| Q6 distinct phrases | 278.00 | 452.42 | 291.06 | 0.94× | 1.57× | 6/20 | 19/20 |
| Q13 phrase ranking | 283.81 | 424.17 | 270.20 | 1.03× | 1.57× | 13/20 | 19/20 |
| report-Q11-100 | 54.20 | 138.60 | 64.13 | 0.89× | 2.29× | 5/20 | 19/20 |
| report-Q14-8 | 47.05 | 80.08 | 44.17 | 1.05× | 1.75× | 16/20 | 19/20 |
| report-Q15-8 | 49.11 | 60.46 | 47.36 | 1.04× | 1.26× | 16/20 | 19/20 |
| phrases8 | 29.18 | 40.14 | 29.41 | 0.99× | 1.34× | 9/20 | 20/20 |
| top8 | 33.59 | 44.06 | 33.63 | 1.01× | 1.27× | 11/20 | 19/20 |
| Q37 URL ranking | 29.15 | 63.57 | 28.50 | 0.99× | 2.07× | 9/20 | 20/20 |
| Q38 Title ranking | 13.11 | 34.58 | 13.32 | 0.99× | 2.60× | 8/20 | 20/20 |
| exact-URL-8 | 110.18 | 166.79 | 124.66 | 0.93× | 1.32× | 8/20 | 17/20 |
| exact-Title-8 | 137.53 | 195.10 | 136.82 | 0.98× | 1.46× | 9/20 | 18/20 |
| short-collisions-exact | 3.98 | 4.05 | 4.02 | 0.94× | 1.04× | 8/20 | 11/20 |
| mix-high | 17.30 | 12.37 | 20.42 | 0.95× | 0.66× | 8/20 | 2/20 |
| mix-low | 19.04 | 12.88 | 18.55 | 1.04× | 0.68× | 11/20 | 1/20 |
| mix-many | 19.92 | 14.41 | 20.17 | 0.95× | 0.62× | 9/20 | 0/20 |
| composite-one | 19.11 | 18.07 | 19.10 | 1.00× | 0.95× | 10/20 | 6/20 |
| composite-hot | 6.05 | 7.49 | 5.97 | 1.02× | 1.21× | 12/20 | 19/20 |
| composite-wide | 27.32 | 19.43 | 26.98 | 0.95× | 0.69× | 7/20 | 1/20 |
| distinct-one | 22.34 | 28.31 | 22.73 | 1.00× | 1.23× | 10/20 | 19/20 |
| distinct-wide | 10.50 | 18.64 | 11.12 | 0.94× | 1.73× | 9/20 | 20/20 |
| distinct-hot | 9.36 | 19.01 | 9.88 | 0.97× | 1.96× | 9/20 | 20/20 |
| distinct-sparse | 5.78 | 6.53 | 6.18 | 0.93× | 1.07× | 5/20 | 15/20 |
| self-many-exact | 27.97 | 38.06 | 28.26 | 0.99× | 1.33× | 8/20 | 19/20 |
| self-many-group | 48.17 | 44.68 | 51.00 | 0.98× | 0.91× | 9/20 | 4/20 |
| self-hot-group | 13.59 | 20.51 | 14.00 | 0.99× | 1.48× | 9/20 | 20/20 |
| self-spread-group | 15.92 | 24.14 | 15.33 | 1.02× | 1.68× | 10/20 | 19/20 |
| self-dict-group | 4.08 | 6.83 | 4.19 | 0.99× | 1.60× | 9/20 | 19/20 |
| large-4-exact | 54.95 | 41.40 | 56.70 | 0.99× | 0.70× | 10/20 | 1/20 |
| large-8-exact | 127.04 | 80.21 | 133.78 | 0.97× | 0.59× | 8/20 | 0/20 |
| large-17-group | 401.97 | 243.42 | 387.75 | 1.04× | 0.61× | 12/20 | 0/20 |
| large-27-exact | 832.38 | 373.42 | 986.75 | 0.89× | 0.38× | 4/20 | 1/20 |

[offsets48-a](offsets48-a.csv)

