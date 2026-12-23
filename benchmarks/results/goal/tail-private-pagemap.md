### tail-private versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| short-collisions-group | 3.75 | 3.36 | 4.05 | 0.91× | 0.82× | 4/10 | 2/10 |
| short-variable-exact | 4.10 | 4.19 | 3.63 | 1.12× | 1.14× | 10/10 | 10/10 |
| short-single-exact | 1.03 | 2.73 | 1.08 | 0.99× | 2.58× | 4/10 | 10/10 |
| short-utf8-group | 3.39 | 4.72 | 4.40 | 0.78× | 1.15× | 0/10 | 8/10 |
| short-letters-group | 2.60 | 3.77 | 3.00 | 0.88× | 1.26× | 1/10 | 9/10 |
| short-digits-exact | 1.91 | 3.95 | 2.70 | 0.69× | 1.44× | 1/10 | 10/10 |
| short-le16-exact | 5.30 | 4.19 | 4.84 | 1.08× | 0.88× | 8/10 | 1/10 |
| short-be16-group | 6.21 | 4.34 | 5.97 | 1.02× | 0.73× | 7/10 | 0/10 |
| short-le15-group | 6.25 | 4.48 | 6.29 | 0.99× | 0.78× | 5/10 | 1/10 |
| short-be15-exact | 97.52 | 4.32 | 1.82 | 51.02× | 2.37× | 10/10 | 10/10 |
| short-le14-exact | 5.25 | 4.42 | 4.60 | 1.14× | 0.85× | 7/10 | 2/10 |
| short-be14-group | 129.19 | 4.77 | 2.74 | 46.68× | 1.65× | 10/10 | 10/10 |
| short-le13-group | 6.43 | 4.54 | 5.85 | 1.10× | 0.77× | 8/10 | 0/10 |
| short-be13-exact | 200.49 | 4.78 | 2.21 | 101.56× | 2.25× | 10/10 | 10/10 |
| short-le12-exact | 6.01 | 4.17 | 5.79 | 1.05× | 0.75× | 6/10 | 1/10 |
| short-be12-group | 181.07 | 4.58 | 2.75 | 66.54× | 1.63× | 10/10 | 10/10 |
| short-le11-group | 6.15 | 4.24 | 5.58 | 1.10× | 0.76× | 10/10 | 0/10 |
| short-be11-exact | 143.36 | 4.48 | 1.86 | 75.65× | 2.23× | 10/10 | 9/10 |
| short-le10-exact | 5.49 | 3.96 | 4.80 | 1.15× | 0.81× | 8/10 | 2/10 |
| short-be10-group | 177.20 | 4.32 | 2.66 | 66.59× | 1.55× | 10/10 | 10/10 |
| short-le9-group | 6.28 | 4.16 | 5.68 | 1.08× | 0.75× | 9/10 | 0/10 |
| short-be9-exact | 1.63 | 3.40 | 1.60 | 1.00× | 2.10× | 5/10 | 10/10 |
| short-le8-exact | 5.18 | 3.81 | 4.72 | 1.10× | 0.84× | 9/10 | 2/10 |
| short-be8-group | 4.53 | 4.19 | 4.33 | 1.05× | 0.87× | 6/10 | 2/10 |
| short-le7-group | 6.27 | 4.24 | 6.14 | 0.99× | 0.68× | 4/10 | 0/10 |
| short-be7-exact | 234.16 | 4.17 | 1.81 | 126.91× | 2.21× | 10/10 | 10/10 |
| short-le6-exact | 5.37 | 4.25 | 5.05 | 1.12× | 0.84× | 10/10 | 1/10 |
| short-be6-group | 326.07 | 4.25 | 2.71 | 119.30× | 1.49× | 10/10 | 9/10 |
| short-le5-group | 5.96 | 4.14 | 5.80 | 1.00× | 0.72× | 5/10 | 0/10 |
| short-be5-exact | 171.58 | 4.20 | 1.87 | 94.78× | 2.21× | 10/10 | 10/10 |
| short-le4-exact | 5.44 | 3.86 | 4.82 | 1.12× | 0.79× | 10/10 | 0/10 |
| short-be4-group | 189.62 | 4.80 | 3.02 | 62.37× | 1.59× | 10/10 | 9/10 |
| short-le3-group | 3.56 | 4.73 | 6.44 | 0.54× | 0.73× | 0/10 | 0/10 |
| short-be3-exact | 251.38 | 4.51 | 1.79 | 134.14× | 2.49× | 10/10 | 10/10 |
| short-le2-exact | 2.41 | 3.99 | 1.85 | 1.22× | 1.98× | 8/10 | 10/10 |
| short-be2-group | 225.92 | 4.35 | 2.72 | 78.48× | 1.51× | 10/10 | 10/10 |

[width46b](width46b.csv)

