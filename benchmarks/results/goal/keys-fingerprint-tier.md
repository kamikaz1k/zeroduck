### keys-fingerprint versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| composite-wide | 28.31 | 18.23 | 33.97 | 0.81× | 0.51× | 0/14 | 0/14 |
| composite-hot | 5.51 | 7.51 | 6.17 | 0.87× | 1.21× | 3/14 | 14/14 |
| composite-sparse | 6.40 | 6.70 | 6.77 | 0.96× | 0.96× | 4/14 | 7/14 |
| composite-one | 20.20 | 18.84 | 19.02 | 1.06× | 0.93× | 13/14 | 4/14 |
| distinct-wide | 14.69 | 18.77 | 18.07 | 0.84× | 1.21× | 4/14 | 8/14 |
| self-spread-group | 12.62 | 19.62 | 11.84 | 1.07× | 1.49× | 12/14 | 14/14 |
| self-many-exact | 31.43 | 36.75 | 26.39 | 1.18× | 1.42× | 12/14 | 14/14 |
| self-dict-group | 4.54 | 7.13 | 4.22 | 1.00× | 1.59× | 7/14 | 14/14 |
| self-many-group | 47.84 | 44.80 | 46.07 | 1.11× | 0.96× | 8/14 | 6/14 |
| spread-dense-NONE-group | 16.90 | 21.92 | 15.84 | 1.05× | 1.35× | 13/14 | 14/14 |
| many-sparse-SNAPPY-group | 18.75 | 18.41 | 17.96 | 1.07× | 1.00× | 11/14 | 7/14 |
| Q37 URL ranking | 28.92 | 61.83 | 29.12 | 1.01× | 2.18× | 7/14 | 14/14 |
| Q38 Title ranking | 13.62 | 34.75 | 13.48 | 0.99× | 2.52× | 6/14 | 14/14 |
| report-Q14-8 | 51.82 | 76.53 | 53.01 | 1.01× | 1.44× | 8/14 | 13/14 |
| report-Q15-8 | 56.75 | 63.71 | 56.72 | 1.00× | 1.10× | 7/14 | 11/14 |
| top8 | 35.29 | 40.30 | 34.95 | 1.01× | 1.14× | 8/14 | 13/14 |
| phrases8 | 30.77 | 36.89 | 31.22 | 0.99× | 1.19× | 3/14 | 13/14 |

[layout46](layout46.csv)

