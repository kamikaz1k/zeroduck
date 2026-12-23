### tail-wide versus tail-mul and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tail-mul | DuckDB | Candidate | vs tail-mul | vs DuckDB | Wins vs tail-mul | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| mix-many | 17.69 | 12.20 | 17.96 | 0.99× | 0.65× | 3/8 | 0/8 |
| mix-low | 14.92 | 9.55 | 14.65 | 1.04× | 0.64× | 6/8 | 0/8 |
| mix-high | 16.17 | 12.67 | 18.19 | 0.98× | 0.66× | 3/8 | 0/8 |
| mix-both | 14.63 | 9.37 | 14.84 | 0.99× | 0.64× | 4/8 | 0/8 |
| mix-long | 19.51 | 27.60 | 19.60 | 0.97× | 0.93× | 2/8 | 3/8 |
| mix-dense | 12.85 | 7.06 | 11.76 | 1.10× | 0.55× | 6/8 | 0/8 |
| self-dict-exact | 2.11 | 4.86 | 1.98 | 1.07× | 2.47× | 6/8 | 8/8 |
| self-hot-exact | 8.40 | 17.17 | 8.34 | 1.01× | 2.06× | 6/8 | 8/8 |
| self-spread-exact | 8.36 | 17.35 | 8.62 | 0.98× | 1.96× | 1/8 | 8/8 |
| phrases8 | 30.44 | 35.66 | 30.73 | 0.99× | 1.15× | 1/8 | 8/8 |
| top8 | 36.23 | 40.84 | 36.15 | 1.00× | 1.12× | 4/8 | 7/8 |
| short-digits-group | 3.74 | 3.84 | 3.66 | 1.02× | 1.03× | 5/8 | 6/8 |
| short-le3-exact | 5.25 | 3.97 | 5.34 | 0.97× | 0.74× | 3/8 | 0/8 |
| short-be3-group | 2.68 | 3.66 | 2.58 | 1.02× | 1.42× | 5/8 | 8/8 |
| short-utf8-exact | 2.36 | 3.56 | 2.17 | 1.14× | 1.65× | 8/8 | 8/8 |
| short-letters-exact | 2.12 | 3.49 | 1.78 | 1.26× | 1.97× | 8/8 | 8/8 |
| short-variable-group | 4.97 | 4.30 | 4.70 | 1.04× | 0.92× | 8/8 | 1/8 |
| short-collisions-exact | 2.32 | 2.89 | 2.42 | 0.96× | 1.20× | 2/8 | 6/8 |

[width46c](width46c.csv)

