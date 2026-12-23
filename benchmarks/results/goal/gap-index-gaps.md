### gap-index versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 272.40 | 461.29 | 293.09 | 0.97× | 1.60× | 11/24 | 24/24 |
| Q13 phrase ranking | 296.30 | 485.95 | 290.87 | 1.03× | 1.52× | 14/24 | 21/24 |
| report-Q14-100 | 495.82 | 1068.69 | 553.40 | 0.94× | 1.90× | 8/24 | 23/24 |
| report-Q15-100 | 474.26 | 776.24 | 469.13 | 1.02× | 1.58× | 14/24 | 23/24 |
| Q37 URL ranking | 31.45 | 60.96 | 30.05 | 1.00× | 2.00× | 12/24 | 23/24 |
| Q38 Title ranking | 13.24 | 34.05 | 13.39 | 1.01× | 2.57× | 14/24 | 24/24 |
| phrases8 | 29.43 | 41.92 | 31.00 | 0.99× | 1.32× | 11/24 | 23/24 |
| top8 | 35.21 | 45.76 | 34.66 | 1.01× | 1.28× | 13/24 | 23/24 |
| exact-URL-8 | 123.56 | 165.40 | 124.31 | 0.99× | 1.33× | 11/24 | 19/24 |
| exact-Title-8 | 138.58 | 211.57 | 148.72 | 1.06× | 1.58× | 17/24 | 23/24 |
| exact-Referer-8 | 120.98 | 169.19 | 121.82 | 1.00× | 1.41× | 12/24 | 22/24 |
| short-be3-group | 3.62 | 5.33 | 3.40 | 0.94× | 1.38× | 9/24 | 21/24 |
| short-be7-group | 3.80 | 5.95 | 3.36 | 1.11× | 1.47× | 15/24 | 24/24 |
| self-hot-group | 14.32 | 24.20 | 15.56 | 0.96× | 1.63× | 9/24 | 24/24 |
| self-many-group | 51.03 | 47.00 | 51.95 | 1.00× | 0.91× | 12/24 | 4/24 |
| self-spread-group | 14.45 | 20.83 | 14.49 | 1.01× | 1.51× | 17/24 | 24/24 |
| self-many-exact | 31.39 | 43.27 | 32.05 | 0.99× | 1.28× | 10/24 | 21/24 |
| short-collisions-exact | 3.58 | 3.31 | 3.56 | 0.97× | 0.94× | 11/24 | 8/24 |
| large-8-exact | 171.97 | 98.89 | 174.68 | 0.91× | 0.60× | 10/24 | 2/24 |
| large-17-group | 519.95 | 329.84 | 513.95 | 0.97× | 0.60× | 10/24 | 2/24 |

[gap47-a](gap47-a.csv) · [gap47-b](gap47-b.csv)

