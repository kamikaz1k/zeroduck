### grow-seven versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| composite-wide | 25.51 | 18.40 | 26.02 | 1.00× | 0.70× | 6/12 | 1/12 |
| mix-long | 16.25 | 15.21 | 16.13 | 0.98× | 0.94× | 6/12 | 3/12 |
| mix-high | 16.08 | 10.29 | 15.41 | 0.98× | 0.64× | 5/12 | 0/12 |
| short-be3-group | 2.93 | 4.68 | 2.66 | 1.03× | 1.61× | 8/12 | 12/12 |
| large-12-exact | 235.80 | 127.34 | 218.82 | 1.11× | 0.66× | 9/12 | 2/12 |
| large-4-exact | 58.15 | 47.17 | 71.84 | 0.80× | 0.59× | 1/12 | 1/12 |
| large-2-exact | 28.45 | 23.13 | 27.87 | 0.99× | 0.75× | 6/12 | 1/12 |
| large-1-exact | 14.92 | 13.16 | 13.96 | 1.03× | 0.87× | 6/12 | 1/12 |
| short-collisions-exact | 2.61 | 3.07 | 2.82 | 0.98× | 1.06× | 5/12 | 9/12 |
| short-be7-group | 2.61 | 3.99 | 2.86 | 0.98× | 1.49× | 5/12 | 12/12 |
| exact-Referer-8 | 123.68 | 162.85 | 135.14 | 0.93× | 1.23× | 3/12 | 11/12 |
| exact-URL-8 | 115.30 | 173.62 | 126.91 | 0.90× | 1.30× | 4/12 | 12/12 |
| exact-Title-8 | 118.99 | 180.97 | 142.36 | 0.89× | 1.31× | 2/12 | 11/12 |
| many-dense-SNAPPY-group | 82.22 | 46.42 | 83.49 | 0.96× | 0.57× | 6/12 | 0/12 |
| self-many-exact | 27.93 | 35.55 | 27.59 | 1.00× | 1.30× | 6/12 | 11/12 |
| self-hot-group | 13.97 | 19.79 | 13.67 | 1.01× | 1.47× | 6/12 | 12/12 |
| self-many-group | 44.45 | 40.26 | 44.43 | 1.00× | 0.92× | 7/12 | 2/12 |
| self-spread-group | 12.40 | 19.83 | 12.27 | 1.00× | 1.54× | 6/12 | 12/12 |
| report-Q15-8 | 51.73 | 61.14 | 53.43 | 0.99× | 1.12× | 3/12 | 11/12 |
| report-Q14-8 | 48.65 | 81.68 | 47.69 | 1.00× | 1.65× | 6/12 | 12/12 |
| top8 | 33.41 | 46.01 | 33.22 | 1.00× | 1.37× | 6/12 | 12/12 |
| phrases8 | 28.88 | 38.10 | 28.38 | 1.02× | 1.37× | 8/12 | 12/12 |
| Q38 Title ranking | 12.88 | 33.52 | 12.91 | 0.99× | 2.54× | 4/12 | 12/12 |
| Q37 URL ranking | 28.64 | 56.14 | 30.71 | 0.93× | 1.86× | 5/12 | 10/12 |
| report-Q15-100 | 397.06 | 701.91 | 440.14 | 0.92× | 1.50× | 3/12 | 12/12 |
| report-Q14-100 | 559.29 | 937.55 | 489.16 | 1.05× | 2.11× | 8/12 | 12/12 |
| Q13 phrase ranking | 335.26 | 597.38 | 272.02 | 1.09× | 1.91× | 9/12 | 11/12 |
| Q6 distinct phrases | 276.75 | 509.37 | 303.91 | 1.04× | 1.72× | 7/12 | 11/12 |
| large-27-exact | 983.74 | 517.28 | 929.11 | 1.02× | 0.46× | 7/12 | 0/12 |
| large-24-exact | 673.24 | 388.91 | 596.46 | 1.11× | 0.53× | 9/12 | 1/12 |
| large-17-group | 447.25 | 265.10 | 328.99 | 1.23× | 0.77× | 8/12 | 3/12 |
| large-8-exact | 153.12 | 90.08 | 130.49 | 1.14× | 0.69× | 8/12 | 0/12 |

[blend48-b](blend48-b.csv)

