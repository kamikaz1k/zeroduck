### tail-pack versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| short-be2-group | 257.76 | 5.89 | 3.54 | 75.39× | 1.41× | 8/8 | 7/8 |
| short-le2-exact | 2.18 | 3.51 | 1.90 | 1.13× | 1.83× | 8/8 | 8/8 |
| short-be3-exact | 249.30 | 4.20 | 1.97 | 126.95× | 2.16× | 8/8 | 8/8 |
| short-le3-group | 3.33 | 4.54 | 6.66 | 0.50× | 0.65× | 0/8 | 0/8 |
| short-be4-group | 187.52 | 4.75 | 7.14 | 28.67× | 0.69× | 8/8 | 0/8 |
| short-le4-exact | 5.78 | 3.76 | 5.22 | 1.11× | 0.74× | 6/8 | 1/8 |
| short-be5-exact | 166.58 | 4.06 | 5.65 | 29.47× | 0.71× | 8/8 | 0/8 |
| short-le5-group | 6.41 | 4.44 | 6.85 | 0.93× | 0.64× | 1/8 | 0/8 |
| short-be6-group | 381.85 | 4.39 | 6.58 | 54.30× | 0.68× | 8/8 | 0/8 |
| short-le6-exact | 5.25 | 3.78 | 5.34 | 0.99× | 0.69× | 3/8 | 0/8 |
| short-be7-exact | 247.76 | 4.79 | 5.51 | 45.11× | 0.81× | 8/8 | 2/8 |
| short-le7-group | 6.47 | 4.56 | 7.44 | 0.89× | 0.63× | 1/8 | 0/8 |
| short-be8-group | 4.60 | 4.01 | 4.61 | 0.99× | 0.87× | 4/8 | 0/8 |
| short-le8-exact | 6.68 | 4.59 | 6.61 | 1.00× | 0.65× | 3/8 | 0/8 |
| short-be9-exact | 1.99 | 4.08 | 1.87 | 1.08× | 2.11× | 6/8 | 8/8 |
| short-le9-group | 7.38 | 4.72 | 6.70 | 1.09× | 0.71× | 6/8 | 0/8 |
| short-be10-group | 195.42 | 5.10 | 3.02 | 69.51× | 1.63× | 8/8 | 8/8 |
| short-le10-exact | 5.22 | 3.96 | 5.37 | 0.99× | 0.73× | 4/8 | 0/8 |
| short-be11-exact | 148.04 | 4.17 | 1.89 | 72.04× | 2.35× | 8/8 | 8/8 |
| short-le11-group | 7.57 | 4.63 | 7.39 | 1.00× | 0.61× | 4/8 | 0/8 |
| short-be12-group | 188.16 | 4.72 | 6.56 | 27.84× | 0.66× | 8/8 | 1/8 |
| short-le12-exact | 5.60 | 3.95 | 7.84 | 0.96× | 0.57× | 3/8 | 0/8 |
| short-be13-exact | 204.64 | 5.21 | 6.64 | 31.86× | 0.76× | 8/8 | 1/8 |
| short-le13-group | 7.28 | 5.44 | 7.66 | 0.99× | 0.69× | 2/8 | 1/8 |
| short-be14-group | 114.06 | 4.76 | 6.17 | 18.78× | 0.79× | 8/8 | 1/8 |
| short-le14-exact | 5.94 | 4.38 | 5.78 | 1.01× | 0.77× | 5/8 | 0/8 |
| short-be15-exact | 85.53 | 4.33 | 5.23 | 16.88× | 0.84× | 8/8 | 0/8 |
| short-le15-group | 6.58 | 4.48 | 6.72 | 1.02× | 0.69× | 5/8 | 1/8 |
| short-be16-group | 7.11 | 4.83 | 6.56 | 1.05× | 0.72× | 6/8 | 0/8 |
| short-le16-exact | 5.06 | 4.03 | 5.15 | 0.98× | 0.78× | 3/8 | 0/8 |
| short-digits-exact | 1.78 | 3.83 | 5.39 | 0.33× | 0.69× | 0/8 | 1/8 |
| short-letters-group | 2.69 | 3.94 | 3.36 | 0.84× | 1.27× | 0/8 | 8/8 |
| short-utf8-group | 2.74 | 4.20 | 6.09 | 0.46× | 0.66× | 0/8 | 1/8 |
| short-single-exact | 1.04 | 2.59 | 1.22 | 0.87× | 2.24× | 0/8 | 8/8 |
| short-variable-exact | 4.32 | 4.39 | 5.30 | 0.82× | 0.87× | 2/8 | 2/8 |
| short-collisions-group | 4.51 | 3.75 | 4.43 | 0.99× | 0.84× | 4/8 | 2/8 |

[width46a](width46a.csv)

