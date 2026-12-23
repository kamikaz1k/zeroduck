### tail-private versus tail-mul and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tail-mul | DuckDB | Candidate | vs tail-mul | vs DuckDB | Wins vs tail-mul | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| mix-many | 17.69 | 12.20 | 18.17 | 1.01× | 0.68× | 5/8 | 0/8 |
| mix-low | 14.92 | 9.55 | 14.68 | 1.00× | 0.65× | 4/8 | 0/8 |
| mix-high | 16.17 | 12.67 | 16.92 | 1.00× | 0.75× | 4/8 | 0/8 |
| mix-both | 14.63 | 9.37 | 14.92 | 0.98× | 0.64× | 3/8 | 0/8 |
| mix-long | 19.51 | 27.60 | 25.33 | 0.96× | 0.87× | 4/8 | 3/8 |
| mix-dense | 12.85 | 7.06 | 12.17 | 1.24× | 0.56× | 5/8 | 0/8 |
| self-dict-exact | 2.11 | 4.86 | 2.20 | 0.97× | 2.24× | 2/8 | 8/8 |
| self-hot-exact | 8.40 | 17.17 | 8.45 | 0.99× | 2.03× | 3/8 | 8/8 |
| self-spread-exact | 8.36 | 17.35 | 8.49 | 0.99× | 1.98× | 3/8 | 8/8 |
| phrases8 | 30.44 | 35.66 | 28.27 | 1.08× | 1.26× | 7/8 | 8/8 |
| top8 | 36.23 | 40.84 | 33.18 | 1.08× | 1.22× | 7/8 | 7/8 |
| short-digits-group | 3.74 | 3.84 | 3.56 | 1.05× | 1.09× | 7/8 | 7/8 |
| short-le3-exact | 5.25 | 3.97 | 4.97 | 1.10× | 0.79× | 6/8 | 0/8 |
| short-be3-group | 2.68 | 3.66 | 2.74 | 0.96× | 1.34× | 3/8 | 8/8 |
| short-utf8-exact | 2.36 | 3.56 | 2.33 | 1.01× | 1.54× | 4/8 | 8/8 |
| short-letters-exact | 2.12 | 3.49 | 2.06 | 1.01× | 1.65× | 6/8 | 8/8 |
| short-variable-group | 4.97 | 4.30 | 4.67 | 1.06× | 0.90× | 7/8 | 1/8 |
| short-collisions-exact | 2.32 | 2.89 | 2.42 | 0.97× | 1.19× | 2/8 | 7/8 |

[width46c](width46c.csv)

