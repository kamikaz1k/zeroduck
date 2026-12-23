### gap-index versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-17-group | 537.04 | 351.16 | 513.95 | 0.97× | 0.66× | 5/12 | 2/12 |
| large-8-exact | 175.45 | 101.25 | 203.88 | 0.94× | 0.55× | 6/12 | 1/12 |
| short-collisions-exact | 3.58 | 3.31 | 3.52 | 1.01× | 0.93× | 7/12 | 3/12 |
| self-many-exact | 32.73 | 42.04 | 31.72 | 1.01× | 1.27× | 7/12 | 10/12 |
| self-spread-group | 13.86 | 19.89 | 13.60 | 1.01× | 1.44× | 9/12 | 12/12 |
| self-many-group | 51.03 | 44.86 | 51.44 | 1.01× | 0.87× | 6/12 | 0/12 |
| self-hot-group | 14.23 | 22.87 | 15.24 | 0.96× | 1.47× | 3/12 | 12/12 |
| short-be7-group | 2.98 | 4.46 | 3.08 | 1.01× | 1.45× | 6/12 | 12/12 |
| short-be3-group | 3.13 | 4.47 | 3.19 | 0.96× | 1.39× | 5/12 | 12/12 |
| exact-Referer-8 | 120.98 | 165.67 | 121.82 | 1.02× | 1.41× | 7/12 | 12/12 |
| exact-Title-8 | 147.97 | 225.43 | 148.72 | 1.05× | 1.66× | 8/12 | 11/12 |
| exact-URL-8 | 120.88 | 165.40 | 123.34 | 0.99× | 1.34× | 5/12 | 9/12 |
| top8 | 34.46 | 44.75 | 34.91 | 0.97× | 1.28× | 4/12 | 12/12 |
| phrases8 | 29.59 | 43.29 | 32.51 | 0.98× | 1.39× | 5/12 | 11/12 |
| Q38 Title ranking | 13.13 | 33.47 | 13.39 | 0.98× | 2.51× | 5/12 | 12/12 |
| Q37 URL ranking | 32.14 | 60.73 | 30.70 | 1.00× | 2.00× | 6/12 | 12/12 |
| report-Q15-100 | 478.78 | 790.96 | 458.97 | 1.05× | 1.66× | 7/12 | 12/12 |
| report-Q14-100 | 541.39 | 1068.69 | 525.20 | 0.98× | 2.06× | 5/12 | 11/12 |
| Q13 phrase ranking | 283.57 | 507.14 | 281.36 | 1.06× | 1.63× | 9/12 | 12/12 |
| Q6 distinct phrases | 264.63 | 447.87 | 292.43 | 0.94× | 1.67× | 5/12 | 12/12 |

[gap47-b](gap47-b.csv)

