### ahead-two versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 264.19 | 442.25 | 247.78 | 1.04× | 1.80× | 13/24 | 24/24 |
| Q13 phrase ranking | 308.98 | 522.08 | 319.86 | 1.13× | 1.59× | 15/24 | 22/24 |
| report-Q14-100 | 445.32 | 1046.80 | 416.89 | 1.10× | 2.42× | 15/24 | 24/24 |
| report-Q15-100 | 400.33 | 699.90 | 386.72 | 1.06× | 1.77× | 14/24 | 23/24 |
| phrases8 | 29.31 | 38.70 | 32.87 | 0.90× | 1.16× | 4/24 | 24/24 |
| top8 | 32.88 | 43.40 | 37.00 | 0.88× | 1.14× | 2/24 | 21/24 |
| Q37 URL ranking | 26.96 | 57.08 | 27.19 | 0.98× | 2.04× | 9/24 | 23/24 |
| Q38 Title ranking | 13.54 | 37.53 | 13.14 | 1.02× | 2.79× | 14/24 | 24/24 |
| exact-Title-8 | 126.46 | 176.03 | 128.18 | 0.98× | 1.38× | 10/24 | 21/24 |
| exact-URL-8 | 117.64 | 164.51 | 125.97 | 0.98× | 1.33× | 11/24 | 23/24 |
| exact-Referer-8 | 112.34 | 163.81 | 111.44 | 1.01× | 1.45× | 15/24 | 23/24 |
| short-be3-exact | 1.96 | 4.05 | 2.00 | 1.02× | 2.05× | 16/24 | 23/24 |
| self-many-exact | 34.28 | 41.31 | 31.66 | 1.08× | 1.29× | 18/24 | 20/24 |
| self-hot-group | 13.66 | 20.29 | 14.23 | 0.97× | 1.46× | 9/24 | 23/24 |
| self-many-group | 54.03 | 52.02 | 49.92 | 1.04× | 0.98× | 14/24 | 11/24 |
| self-spread-group | 12.22 | 19.54 | 12.73 | 0.97× | 1.50× | 6/24 | 24/24 |
| short-collisions-exact | 3.56 | 3.71 | 3.49 | 1.01× | 1.10× | 14/24 | 18/24 |
| large-4-exact | 60.88 | 52.79 | 63.90 | 0.97× | 0.79× | 7/24 | 3/24 |
| large-8-exact | 132.66 | 79.32 | 106.47 | 1.24× | 0.72× | 22/24 | 2/24 |
| large-17-group | 403.86 | 247.81 | 313.21 | 1.19× | 0.73× | 21/24 | 6/24 |
| large-27-exact | 821.04 | 333.50 | 713.34 | 1.21× | 0.44× | 19/24 | 0/24 |

[ahead48-a](ahead48-a.csv) · [ahead48-b](ahead48-b.csv)

