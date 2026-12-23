### gap-flush versus gap-fast and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | gap-fast | DuckDB | Candidate | vs gap-fast | vs DuckDB | Wins vs gap-fast | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 260.15 | 433.02 | 267.26 | 0.98× | 1.64× | 5/12 | 12/12 |
| Q13 phrase ranking | 258.48 | 428.74 | 293.79 | 0.87× | 1.38× | 4/12 | 9/12 |
| report-Q14-100 | 469.25 | 1035.61 | 457.83 | 1.06× | 2.26× | 8/12 | 12/12 |
| report-Q15-100 | 528.11 | 642.38 | 447.35 | 1.26× | 1.41× | 8/12 | 12/12 |
| Q37 URL ranking | 27.58 | 58.09 | 27.33 | 1.01× | 2.07× | 7/12 | 12/12 |
| Q38 Title ranking | 13.54 | 34.78 | 13.50 | 0.97× | 2.58× | 5/12 | 12/12 |
| phrases8 | 28.18 | 37.50 | 29.37 | 0.98× | 1.27× | 5/12 | 12/12 |
| top8 | 32.79 | 40.21 | 32.69 | 1.01× | 1.25× | 10/12 | 12/12 |
| exact-URL-8 | 123.12 | 155.27 | 125.48 | 1.02× | 1.17× | 7/12 | 10/12 |
| exact-Title-8 | 122.40 | 176.06 | 124.47 | 0.93× | 1.35× | 4/12 | 11/12 |
| exact-Referer-8 | 116.19 | 161.82 | 113.47 | 0.98× | 1.32× | 4/12 | 9/12 |
| short-be3-group | 3.08 | 4.62 | 3.15 | 1.01× | 1.46× | 7/12 | 12/12 |
| short-be7-group | 3.20 | 4.74 | 3.13 | 1.02× | 1.48× | 6/12 | 12/12 |
| self-hot-group | 13.75 | 19.48 | 13.96 | 0.98× | 1.38× | 3/12 | 12/12 |
| self-many-group | 50.54 | 41.55 | 49.54 | 0.99× | 0.88× | 5/12 | 2/12 |
| self-spread-group | 13.87 | 22.31 | 14.27 | 0.99× | 1.51× | 5/12 | 12/12 |
| self-many-exact | 30.54 | 40.18 | 30.28 | 1.04× | 1.34× | 9/12 | 11/12 |
| short-collisions-exact | 2.63 | 3.11 | 2.64 | 1.01× | 1.16× | 7/12 | 10/12 |
| large-8-exact | 140.31 | 81.81 | 127.49 | 1.02× | 0.63× | 6/12 | 0/12 |
| large-17-group | 398.93 | 250.97 | 438.81 | 1.02× | 0.61× | 7/12 | 1/12 |

[seal47-a](seal47-a.csv) · [seal47-b](seal47-b.csv)

