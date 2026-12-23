### gap-fast versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 272.40 | 461.29 | 291.74 | 0.92× | 1.53× | 8/24 | 19/24 |
| Q13 phrase ranking | 296.30 | 485.95 | 301.57 | 1.05× | 1.58× | 14/24 | 21/24 |
| report-Q14-100 | 495.82 | 1068.69 | 525.86 | 0.92× | 1.99× | 8/24 | 22/24 |
| report-Q15-100 | 474.26 | 776.24 | 484.80 | 0.99× | 1.44× | 10/24 | 19/24 |
| Q37 URL ranking | 31.45 | 60.96 | 30.24 | 1.00× | 2.00× | 12/24 | 24/24 |
| Q38 Title ranking | 13.24 | 34.05 | 13.07 | 1.02× | 2.54× | 16/24 | 24/24 |
| phrases8 | 29.43 | 41.92 | 30.21 | 0.98× | 1.34× | 8/24 | 23/24 |
| top8 | 35.21 | 45.76 | 33.99 | 1.01× | 1.34× | 14/24 | 23/24 |
| exact-URL-8 | 123.56 | 165.40 | 133.73 | 0.97× | 1.27× | 10/24 | 18/24 |
| exact-Title-8 | 138.58 | 211.57 | 148.43 | 0.92× | 1.35× | 6/24 | 18/24 |
| exact-Referer-8 | 120.98 | 169.19 | 131.08 | 1.01× | 1.39× | 13/24 | 20/24 |
| short-be3-group | 3.62 | 5.33 | 3.88 | 1.00× | 1.50× | 12/24 | 24/24 |
| short-be7-group | 3.80 | 5.95 | 3.28 | 1.06× | 1.53× | 16/24 | 24/24 |
| self-hot-group | 14.32 | 24.20 | 14.92 | 0.98× | 1.60× | 7/24 | 24/24 |
| self-many-group | 51.03 | 47.00 | 50.81 | 1.00× | 0.91× | 13/24 | 5/24 |
| self-spread-group | 14.45 | 20.83 | 13.73 | 1.04× | 1.54× | 14/24 | 24/24 |
| self-many-exact | 31.39 | 43.27 | 32.98 | 0.99× | 1.24× | 9/24 | 22/24 |
| short-collisions-exact | 3.58 | 3.31 | 3.60 | 1.02× | 0.97× | 13/24 | 10/24 |
| large-8-exact | 171.97 | 98.89 | 171.50 | 0.92× | 0.60× | 9/24 | 3/24 |
| large-17-group | 519.95 | 329.84 | 479.26 | 1.04× | 0.61× | 14/24 | 5/24 |

[gap47-a](gap47-a.csv) · [gap47-b](gap47-b.csv)

