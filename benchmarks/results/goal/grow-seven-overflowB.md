### grow-seven versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| composite-wide | 25.06 | 17.06 | 25.23 | 1.03× | 0.67× | 8/12 | 0/12 |
| mix-long | 16.21 | 15.04 | 16.24 | 0.99× | 0.87× | 6/12 | 3/12 |
| mix-high | 17.41 | 12.32 | 18.72 | 0.97× | 0.68× | 4/12 | 0/12 |
| short-be3-group | 2.96 | 4.46 | 2.93 | 1.03× | 1.54× | 7/12 | 12/12 |
| large-12-exact | 252.30 | 133.98 | 193.16 | 1.36× | 0.66× | 11/12 | 0/12 |
| large-4-exact | 51.94 | 41.08 | 65.89 | 0.80× | 0.64× | 3/12 | 0/12 |
| large-2-exact | 28.12 | 21.73 | 26.71 | 1.04× | 0.81× | 9/12 | 0/12 |
| large-1-exact | 14.10 | 11.98 | 14.12 | 1.04× | 0.79× | 7/12 | 0/12 |
| short-collisions-exact | 3.47 | 3.50 | 3.56 | 1.02× | 1.01× | 7/12 | 6/12 |
| short-be7-group | 3.68 | 5.23 | 3.52 | 0.97× | 1.37× | 5/12 | 9/12 |
| exact-Referer-8 | 112.79 | 154.65 | 122.87 | 0.90× | 1.24× | 2/12 | 10/12 |
| exact-URL-8 | 136.83 | 201.28 | 138.47 | 0.83× | 1.39× | 4/12 | 10/12 |
| exact-Title-8 | 123.72 | 170.83 | 133.32 | 0.95× | 1.28× | 5/12 | 11/12 |
| many-dense-SNAPPY-group | 73.07 | 46.44 | 80.73 | 0.99× | 0.59× | 6/12 | 0/12 |
| self-many-exact | 29.82 | 36.13 | 29.91 | 0.99× | 1.25× | 5/12 | 11/12 |
| self-hot-group | 13.38 | 19.40 | 13.21 | 1.01× | 1.46× | 7/12 | 12/12 |
| self-many-group | 44.98 | 43.33 | 46.65 | 1.00× | 0.93× | 6/12 | 3/12 |
| self-spread-group | 13.10 | 18.97 | 12.32 | 1.00× | 1.49× | 7/12 | 12/12 |
| report-Q15-8 | 52.61 | 61.47 | 51.40 | 1.01× | 1.19× | 6/12 | 11/12 |
| report-Q14-8 | 47.34 | 75.44 | 47.78 | 1.00× | 1.58× | 7/12 | 12/12 |
| top8 | 34.48 | 44.57 | 32.11 | 1.01× | 1.27× | 7/12 | 11/12 |
| phrases8 | 28.84 | 38.54 | 29.83 | 0.99× | 1.28× | 4/12 | 11/12 |
| Q38 Title ranking | 13.76 | 36.59 | 15.53 | 0.93× | 2.50× | 2/12 | 12/12 |
| Q37 URL ranking | 26.31 | 55.47 | 26.93 | 1.02× | 2.01× | 7/12 | 12/12 |
| report-Q15-100 | 435.08 | 651.80 | 410.01 | 1.04× | 1.50× | 7/12 | 10/12 |
| report-Q14-100 | 418.45 | 968.65 | 425.05 | 0.99× | 2.17× | 5/12 | 12/12 |
| Q13 phrase ranking | 265.23 | 583.41 | 258.95 | 0.99× | 2.04× | 6/12 | 11/12 |
| Q6 distinct phrases | 251.70 | 450.58 | 245.44 | 0.96× | 1.75× | 5/12 | 12/12 |
| large-24-exact | 742.61 | 492.83 | 692.61 | 1.05× | 0.68× | 8/12 | 1/12 |
| large-17-group | 394.62 | 257.30 | 355.06 | 1.14× | 0.70× | 9/12 | 1/12 |
| large-8-exact | 136.89 | 78.39 | 124.43 | 1.04× | 0.62× | 9/12 | 1/12 |

[seven47-b](seven47-b.csv)

