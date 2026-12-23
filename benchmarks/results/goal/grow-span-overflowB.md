### grow-span versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| composite-wide | 25.06 | 17.06 | 24.92 | 1.01× | 0.68× | 9/12 | 0/12 |
| mix-long | 16.21 | 15.04 | 15.74 | 1.04× | 0.95× | 8/12 | 4/12 |
| mix-high | 17.41 | 12.32 | 16.15 | 1.03× | 0.74× | 7/12 | 1/12 |
| short-be3-group | 2.96 | 4.46 | 2.93 | 1.00× | 1.51× | 6/12 | 12/12 |
| large-12-exact | 252.30 | 133.98 | 637.34 | 0.40× | 0.21× | 0/12 | 0/12 |
| large-4-exact | 51.94 | 41.08 | 72.94 | 0.77× | 0.59× | 2/12 | 0/12 |
| large-2-exact | 28.12 | 21.73 | 27.61 | 1.00× | 0.78× | 6/12 | 1/12 |
| large-1-exact | 14.10 | 11.98 | 14.79 | 0.99× | 0.74× | 4/12 | 0/12 |
| short-collisions-exact | 3.47 | 3.50 | 3.54 | 1.01× | 1.03× | 7/12 | 6/12 |
| short-be7-group | 3.68 | 5.23 | 3.38 | 1.05× | 1.56× | 7/12 | 12/12 |
| exact-Referer-8 | 112.79 | 154.65 | 122.09 | 0.88× | 1.24× | 2/12 | 9/12 |
| exact-URL-8 | 136.83 | 201.28 | 135.73 | 0.90× | 1.38× | 5/12 | 12/12 |
| exact-Title-8 | 123.72 | 170.83 | 142.28 | 0.88× | 1.24× | 2/12 | 11/12 |
| many-dense-SNAPPY-group | 73.07 | 46.44 | 74.91 | 1.01× | 0.60× | 6/12 | 0/12 |
| self-many-exact | 29.82 | 36.13 | 30.90 | 0.97× | 1.20× | 2/12 | 11/12 |
| self-hot-group | 13.38 | 19.40 | 13.38 | 1.00× | 1.46× | 6/12 | 12/12 |
| self-many-group | 44.98 | 43.33 | 45.59 | 0.98× | 0.91× | 4/12 | 3/12 |
| self-spread-group | 13.10 | 18.97 | 13.04 | 1.00× | 1.48× | 7/12 | 12/12 |
| report-Q15-8 | 52.61 | 61.47 | 52.68 | 1.00× | 1.12× | 6/12 | 10/12 |
| report-Q14-8 | 47.34 | 75.44 | 47.23 | 1.01× | 1.58× | 8/12 | 12/12 |
| top8 | 34.48 | 44.57 | 33.81 | 1.00× | 1.25× | 3/12 | 10/12 |
| phrases8 | 28.84 | 38.54 | 29.61 | 1.00× | 1.27× | 5/12 | 12/12 |
| Q38 Title ranking | 13.76 | 36.59 | 13.09 | 1.04× | 2.65× | 7/12 | 12/12 |
| Q37 URL ranking | 26.31 | 55.47 | 25.73 | 1.04× | 2.10× | 7/12 | 12/12 |
| report-Q15-100 | 435.08 | 651.80 | 431.61 | 1.01× | 1.51× | 6/12 | 11/12 |
| report-Q14-100 | 418.45 | 968.65 | 420.29 | 1.01× | 2.22× | 6/12 | 12/12 |
| Q13 phrase ranking | 265.23 | 583.41 | 297.84 | 1.05× | 1.91× | 8/12 | 12/12 |
| Q6 distinct phrases | 251.70 | 450.58 | 245.13 | 0.99× | 1.70× | 6/12 | 12/12 |
| large-24-exact | 742.61 | 492.83 | 13281.81 | 0.06× | 0.04× | 0/12 | 0/12 |
| large-17-group | 394.62 | 257.30 | 1930.17 | 0.21× | 0.14× | 0/12 | 0/12 |
| large-8-exact | 136.89 | 78.39 | 231.85 | 0.62× | 0.34× | 1/12 | 0/12 |

[seven47-b](seven47-b.csv)

