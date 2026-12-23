### grow-blend versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| composite-wide | 25.51 | 18.40 | 26.62 | 0.98× | 0.70× | 4/12 | 0/12 |
| mix-long | 16.25 | 15.21 | 17.42 | 0.97× | 0.90× | 4/12 | 4/12 |
| mix-high | 16.08 | 10.29 | 16.00 | 1.00× | 0.65× | 6/12 | 0/12 |
| short-be3-group | 2.93 | 4.68 | 2.65 | 1.00× | 1.62× | 7/12 | 12/12 |
| large-12-exact | 235.80 | 127.34 | 195.76 | 1.17× | 0.66× | 9/12 | 1/12 |
| large-4-exact | 58.15 | 47.17 | 80.68 | 0.75× | 0.59× | 2/12 | 1/12 |
| large-2-exact | 28.45 | 23.13 | 26.76 | 1.05× | 0.84× | 9/12 | 2/12 |
| large-1-exact | 14.92 | 13.16 | 14.32 | 1.01× | 0.81× | 8/12 | 3/12 |
| short-collisions-exact | 2.61 | 3.07 | 2.80 | 1.00× | 1.07× | 6/12 | 8/12 |
| short-be7-group | 2.61 | 3.99 | 2.59 | 1.02× | 1.51× | 9/12 | 12/12 |
| exact-Referer-8 | 123.68 | 162.85 | 159.12 | 0.83× | 1.03× | 2/12 | 7/12 |
| exact-URL-8 | 115.30 | 173.62 | 123.96 | 0.91× | 1.25× | 3/12 | 12/12 |
| exact-Title-8 | 118.99 | 180.97 | 135.90 | 0.88× | 1.36× | 1/12 | 9/12 |
| many-dense-SNAPPY-group | 82.22 | 46.42 | 80.17 | 1.00× | 0.61× | 6/12 | 0/12 |
| self-many-exact | 27.93 | 35.55 | 27.56 | 1.01× | 1.30× | 7/12 | 11/12 |
| self-hot-group | 13.97 | 19.79 | 13.62 | 1.02× | 1.47× | 8/12 | 12/12 |
| self-many-group | 44.45 | 40.26 | 45.00 | 1.01× | 0.90× | 6/12 | 1/12 |
| self-spread-group | 12.40 | 19.83 | 12.91 | 0.99× | 1.53× | 5/12 | 12/12 |
| report-Q15-8 | 51.73 | 61.14 | 51.77 | 1.00× | 1.16× | 6/12 | 12/12 |
| report-Q14-8 | 48.65 | 81.68 | 49.75 | 1.01× | 1.65× | 7/12 | 11/12 |
| top8 | 33.41 | 46.01 | 34.01 | 1.00× | 1.38× | 5/12 | 12/12 |
| phrases8 | 28.88 | 38.10 | 28.62 | 1.02× | 1.33× | 7/12 | 12/12 |
| Q38 Title ranking | 12.88 | 33.52 | 12.91 | 0.99× | 2.56× | 5/12 | 11/12 |
| Q37 URL ranking | 28.64 | 56.14 | 28.16 | 1.03× | 2.02× | 8/12 | 11/12 |
| report-Q15-100 | 397.06 | 701.91 | 490.33 | 0.86× | 1.28× | 2/12 | 12/12 |
| report-Q14-100 | 559.29 | 937.55 | 429.98 | 1.20× | 2.19× | 8/12 | 12/12 |
| Q13 phrase ranking | 335.26 | 597.38 | 308.12 | 0.88× | 1.45× | 5/12 | 12/12 |
| Q6 distinct phrases | 276.75 | 509.37 | 269.79 | 1.07× | 1.95× | 7/12 | 11/12 |
| large-27-exact | 983.74 | 517.28 | 854.07 | 1.16× | 0.54× | 9/12 | 0/12 |
| large-24-exact | 673.24 | 388.91 | 593.49 | 1.16× | 0.56× | 7/12 | 0/12 |
| large-17-group | 447.25 | 265.10 | 362.23 | 1.23× | 0.76× | 10/12 | 3/12 |
| large-8-exact | 153.12 | 90.08 | 166.16 | 1.00× | 0.58× | 6/12 | 1/12 |

[blend48-b](blend48-b.csv)

