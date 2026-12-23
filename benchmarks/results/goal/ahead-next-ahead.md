### ahead-next versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 264.19 | 442.25 | 249.39 | 1.06× | 1.68× | 15/24 | 22/24 |
| Q13 phrase ranking | 308.98 | 522.08 | 283.60 | 1.07× | 1.56× | 15/24 | 20/24 |
| report-Q14-100 | 445.32 | 1046.80 | 436.59 | 1.05× | 2.34× | 14/24 | 24/24 |
| report-Q15-100 | 400.33 | 699.90 | 363.32 | 1.04× | 1.77× | 16/24 | 22/24 |
| phrases8 | 29.31 | 38.70 | 29.06 | 1.02× | 1.30× | 13/24 | 22/24 |
| top8 | 32.88 | 43.40 | 33.86 | 0.97× | 1.23× | 8/24 | 21/24 |
| Q37 URL ranking | 26.96 | 57.08 | 26.25 | 1.02× | 2.14× | 15/24 | 24/24 |
| Q38 Title ranking | 13.54 | 37.53 | 12.87 | 1.04× | 2.79× | 17/24 | 24/24 |
| exact-Title-8 | 126.46 | 176.03 | 125.09 | 0.97× | 1.39× | 9/24 | 23/24 |
| exact-URL-8 | 117.64 | 164.51 | 121.99 | 0.95× | 1.24× | 10/24 | 19/24 |
| exact-Referer-8 | 112.34 | 163.81 | 110.04 | 1.01× | 1.43× | 14/24 | 23/24 |
| short-be3-exact | 1.96 | 4.05 | 2.07 | 0.97× | 1.92× | 11/24 | 22/24 |
| self-many-exact | 34.28 | 41.31 | 31.65 | 1.04× | 1.24× | 14/24 | 20/24 |
| self-hot-group | 13.66 | 20.29 | 14.45 | 0.98× | 1.50× | 7/24 | 24/24 |
| self-many-group | 54.03 | 52.02 | 52.81 | 0.94× | 0.92× | 9/24 | 9/24 |
| self-spread-group | 12.22 | 19.54 | 12.81 | 0.96× | 1.51× | 5/24 | 24/24 |
| short-collisions-exact | 3.56 | 3.71 | 3.10 | 1.07× | 1.17× | 15/24 | 19/24 |
| large-4-exact | 60.88 | 52.79 | 64.93 | 0.94× | 0.73× | 9/24 | 3/24 |
| large-8-exact | 132.66 | 79.32 | 119.80 | 1.13× | 0.69× | 19/24 | 0/24 |
| large-17-group | 403.86 | 247.81 | 377.11 | 1.06× | 0.61× | 13/24 | 5/24 |
| large-27-exact | 821.04 | 333.50 | 723.92 | 1.13× | 0.45× | 20/24 | 0/24 |

[ahead48-a](ahead48-a.csv) · [ahead48-b](ahead48-b.csv)

