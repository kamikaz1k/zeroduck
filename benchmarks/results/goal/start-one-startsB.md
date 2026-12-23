### start-one versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-27-exact | 891.16 | 342.77 | 848.63 | 1.10× | 0.41× | 8/12 | 0/12 |
| large-17-group | 404.91 | 261.29 | 386.19 | 0.98× | 0.69× | 6/12 | 1/12 |
| large-8-exact | 135.76 | 99.00 | 135.50 | 1.01× | 0.71× | 6/12 | 4/12 |
| large-4-exact | 54.65 | 40.63 | 57.16 | 0.97× | 0.73× | 5/12 | 1/12 |
| short-collisions-exact | 2.65 | 3.28 | 2.57 | 1.01× | 1.28× | 6/12 | 11/12 |
| self-spread-group | 12.92 | 19.10 | 12.86 | 0.97× | 1.51× | 4/12 | 11/12 |
| self-many-group | 47.59 | 45.06 | 48.24 | 1.04× | 1.00× | 9/12 | 6/12 |
| self-hot-group | 15.32 | 21.81 | 15.35 | 0.98× | 1.46× | 5/12 | 12/12 |
| self-many-exact | 36.79 | 47.44 | 36.60 | 1.04× | 1.33× | 8/12 | 12/12 |
| short-be3-exact | 1.56 | 3.47 | 1.65 | 0.94× | 2.10× | 2/12 | 12/12 |
| exact-Referer-8 | 111.59 | 160.96 | 116.60 | 0.97× | 1.31× | 5/12 | 11/12 |
| exact-URL-8 | 103.53 | 151.49 | 114.39 | 0.93× | 1.29× | 3/12 | 10/12 |
| exact-Title-8 | 115.81 | 170.46 | 121.92 | 0.96× | 1.38× | 3/12 | 12/12 |
| Q38 Title ranking | 13.64 | 37.82 | 15.72 | 0.93× | 2.45× | 5/12 | 12/12 |
| Q37 URL ranking | 26.45 | 55.35 | 31.07 | 0.84× | 1.78× | 0/12 | 12/12 |
| top8 | 32.52 | 39.63 | 35.89 | 0.90× | 1.11× | 1/12 | 12/12 |
| phrases8 | 28.55 | 35.85 | 32.07 | 0.89× | 1.10× | 0/12 | 11/12 |
| report-Q15-100 | 515.62 | 665.81 | 365.55 | 1.25× | 1.66× | 8/12 | 11/12 |
| report-Q14-100 | 390.01 | 870.80 | 369.57 | 1.05× | 2.35× | 8/12 | 12/12 |
| Q13 phrase ranking | 301.70 | 435.51 | 271.69 | 1.04× | 1.64× | 8/12 | 11/12 |
| Q6 distinct phrases | 236.58 | 399.23 | 243.34 | 0.97× | 1.63× | 4/12 | 12/12 |

[starts48-b](starts48-b.csv)

