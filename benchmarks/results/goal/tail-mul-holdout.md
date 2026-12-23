### tail-mul versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| short-be2-group | 257.76 | 5.89 | 3.24 | 73.22× | 1.49× | 8/8 | 7/8 |
| short-le2-exact | 2.18 | 3.51 | 1.97 | 1.13× | 1.81× | 7/8 | 8/8 |
| short-be3-exact | 249.30 | 4.20 | 2.05 | 119.73× | 2.13× | 8/8 | 8/8 |
| short-le3-group | 3.33 | 4.54 | 7.34 | 0.46× | 0.62× | 0/8 | 0/8 |
| short-be4-group | 187.52 | 4.75 | 2.97 | 63.47× | 1.55× | 8/8 | 8/8 |
| short-le4-exact | 5.78 | 3.76 | 5.28 | 1.08× | 0.71× | 7/8 | 1/8 |
| short-be5-exact | 166.58 | 4.06 | 1.78 | 95.01× | 2.24× | 8/8 | 8/8 |
| short-le5-group | 6.41 | 4.44 | 7.17 | 0.86× | 0.60× | 1/8 | 0/8 |
| short-be6-group | 381.85 | 4.39 | 3.38 | 119.02× | 1.46× | 8/8 | 8/8 |
| short-le6-exact | 5.25 | 3.78 | 5.12 | 1.02× | 0.66× | 5/8 | 0/8 |
| short-be7-exact | 247.76 | 4.79 | 1.98 | 121.69× | 2.30× | 8/8 | 8/8 |
| short-le7-group | 6.47 | 4.56 | 7.00 | 0.91× | 0.64× | 0/8 | 0/8 |
| short-be8-group | 4.60 | 4.01 | 4.69 | 1.00× | 0.84× | 4/8 | 1/8 |
| short-le8-exact | 6.68 | 4.59 | 8.70 | 0.89× | 0.53× | 2/8 | 0/8 |
| short-be9-exact | 1.99 | 4.08 | 2.08 | 0.93× | 1.95× | 3/8 | 8/8 |
| short-le9-group | 7.38 | 4.72 | 6.63 | 1.09× | 0.71× | 5/8 | 1/8 |
| short-be10-group | 195.42 | 5.10 | 3.31 | 61.35× | 1.49× | 8/8 | 8/8 |
| short-le10-exact | 5.22 | 3.96 | 5.23 | 1.01× | 0.78× | 6/8 | 0/8 |
| short-be11-exact | 148.04 | 4.17 | 1.78 | 73.01× | 2.37× | 8/8 | 8/8 |
| short-le11-group | 7.57 | 4.63 | 7.66 | 1.01× | 0.62× | 5/8 | 0/8 |
| short-be12-group | 188.16 | 4.72 | 3.25 | 58.47× | 1.47× | 8/8 | 8/8 |
| short-le12-exact | 5.60 | 3.95 | 5.91 | 0.92× | 0.68× | 1/8 | 0/8 |
| short-be13-exact | 204.64 | 5.21 | 2.03 | 98.75× | 2.38× | 8/8 | 8/8 |
| short-le13-group | 7.28 | 5.44 | 8.47 | 0.85× | 0.63× | 2/8 | 0/8 |
| short-be14-group | 114.06 | 4.76 | 2.85 | 39.28× | 1.63× | 8/8 | 8/8 |
| short-le14-exact | 5.94 | 4.38 | 6.15 | 0.92× | 0.69× | 2/8 | 0/8 |
| short-be15-exact | 85.53 | 4.33 | 1.82 | 46.03× | 2.28× | 8/8 | 8/8 |
| short-le15-group | 6.58 | 4.48 | 6.94 | 0.98× | 0.64× | 4/8 | 0/8 |
| short-be16-group | 7.11 | 4.83 | 6.91 | 1.02× | 0.69× | 5/8 | 0/8 |
| short-le16-exact | 5.06 | 4.03 | 5.17 | 1.00× | 0.78× | 4/8 | 0/8 |
| short-digits-exact | 1.78 | 3.83 | 2.81 | 0.63× | 1.29× | 0/8 | 8/8 |
| short-letters-group | 2.69 | 3.94 | 3.19 | 0.87× | 1.24× | 1/8 | 8/8 |
| short-utf8-group | 2.74 | 4.20 | 3.43 | 0.80× | 1.18× | 0/8 | 8/8 |
| short-single-exact | 1.04 | 2.59 | 1.05 | 0.97× | 2.51× | 2/8 | 8/8 |
| short-variable-exact | 4.32 | 4.39 | 4.26 | 0.96× | 1.05× | 3/8 | 6/8 |
| short-collisions-group | 4.51 | 3.75 | 4.37 | 0.96× | 0.76× | 3/8 | 1/8 |

[width46a](width46a.csv)

