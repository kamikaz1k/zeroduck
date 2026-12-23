### grow-span versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-8-exact | 137.23 | 80.46 | 237.86 | 0.60× | 0.36× | 1/24 | 1/24 |
| large-17-group | 401.36 | 261.83 | 1949.08 | 0.21× | 0.14× | 0/24 | 0/24 |
| large-24-exact | 699.39 | 456.78 | 13138.15 | 0.05× | 0.04× | 0/24 | 0/24 |
| Q6 distinct phrases | 244.67 | 402.56 | 241.12 | 1.02× | 1.67× | 14/24 | 24/24 |
| Q13 phrase ranking | 269.25 | 528.56 | 279.09 | 1.02× | 1.81× | 14/24 | 22/24 |
| report-Q14-100 | 433.88 | 993.70 | 450.95 | 0.99× | 2.20× | 10/24 | 24/24 |
| report-Q15-100 | 425.21 | 623.58 | 413.85 | 1.01× | 1.48× | 13/24 | 23/24 |
| Q37 URL ranking | 27.37 | 56.12 | 26.35 | 1.02× | 2.10× | 14/24 | 24/24 |
| Q38 Title ranking | 13.76 | 37.34 | 13.73 | 1.02× | 2.66× | 13/24 | 24/24 |
| phrases8 | 30.09 | 40.52 | 31.66 | 0.99× | 1.27× | 10/24 | 23/24 |
| top8 | 38.54 | 55.26 | 38.03 | 1.00× | 1.37× | 10/24 | 22/24 |
| report-Q14-8 | 49.04 | 77.55 | 48.94 | 1.00× | 1.56× | 14/24 | 23/24 |
| report-Q15-8 | 53.78 | 63.85 | 52.89 | 1.00× | 1.12× | 13/24 | 21/24 |
| self-spread-group | 12.64 | 19.53 | 13.07 | 1.00× | 1.52× | 12/24 | 24/24 |
| self-many-group | 46.36 | 45.79 | 45.88 | 0.99× | 0.92× | 8/24 | 6/24 |
| self-hot-group | 13.68 | 20.12 | 13.80 | 1.00× | 1.46× | 12/24 | 24/24 |
| self-many-exact | 30.94 | 38.69 | 32.39 | 0.98× | 1.22× | 8/24 | 22/24 |
| many-dense-SNAPPY-group | 80.69 | 47.28 | 78.62 | 1.02× | 0.59× | 13/24 | 0/24 |
| exact-Title-8 | 127.13 | 175.25 | 144.20 | 0.86× | 1.24× | 4/24 | 19/24 |
| exact-URL-8 | 120.86 | 177.39 | 136.30 | 0.86× | 1.31× | 8/24 | 22/24 |
| exact-Referer-8 | 115.17 | 156.59 | 127.15 | 0.89× | 1.27× | 6/24 | 20/24 |
| short-be7-group | 3.16 | 4.60 | 2.96 | 1.00× | 1.52× | 11/24 | 24/24 |
| short-collisions-exact | 3.54 | 3.55 | 3.64 | 1.01× | 1.12× | 14/24 | 15/24 |
| large-1-exact | 14.41 | 11.92 | 15.06 | 0.99× | 0.73× | 10/24 | 1/24 |
| large-2-exact | 28.70 | 22.47 | 27.02 | 1.00× | 0.77× | 12/24 | 3/24 |
| large-4-exact | 55.96 | 41.81 | 73.11 | 0.77× | 0.61× | 3/24 | 1/24 |
| large-12-exact | 235.16 | 132.49 | 644.24 | 0.37× | 0.21× | 0/24 | 0/24 |
| short-be3-group | 3.42 | 4.90 | 3.30 | 1.00× | 1.51× | 12/24 | 24/24 |
| mix-high | 16.41 | 11.72 | 16.53 | 1.01× | 0.70× | 12/24 | 1/24 |
| mix-long | 17.59 | 16.82 | 17.05 | 1.06× | 1.00× | 18/24 | 12/24 |
| composite-wide | 25.93 | 17.97 | 26.02 | 1.01× | 0.68× | 15/24 | 0/24 |

[seven47-a](seven47-a.csv) · [seven47-b](seven47-b.csv)

