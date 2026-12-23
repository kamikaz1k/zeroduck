### key-short versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| composite-wide | 28.31 | 18.23 | 28.43 | 0.98× | 0.62× | 6/14 | 0/14 |
| composite-hot | 5.51 | 7.51 | 5.78 | 0.93× | 1.35× | 3/14 | 14/14 |
| composite-sparse | 6.40 | 6.70 | 6.55 | 0.96× | 0.98× | 4/14 | 5/14 |
| composite-one | 20.20 | 18.84 | 20.05 | 1.01× | 0.88× | 7/14 | 4/14 |
| distinct-wide | 14.69 | 18.77 | 15.81 | 1.10× | 1.44× | 9/14 | 13/14 |
| self-spread-group | 12.62 | 19.62 | 12.21 | 1.07× | 1.53× | 13/14 | 14/14 |
| self-many-exact | 31.43 | 36.75 | 25.72 | 1.17× | 1.42× | 11/14 | 13/14 |
| self-dict-group | 4.54 | 7.13 | 4.84 | 0.87× | 1.42× | 1/14 | 14/14 |
| self-many-group | 47.84 | 44.80 | 38.54 | 1.17× | 1.11× | 12/14 | 10/14 |
| spread-dense-NONE-group | 16.90 | 21.92 | 15.60 | 1.07× | 1.35× | 12/14 | 14/14 |
| many-sparse-SNAPPY-group | 18.75 | 18.41 | 18.77 | 1.01× | 0.95× | 9/14 | 2/14 |
| Q37 URL ranking | 28.92 | 61.83 | 28.89 | 1.01× | 2.20× | 7/14 | 14/14 |
| Q38 Title ranking | 13.62 | 34.75 | 13.63 | 0.98× | 2.56× | 5/14 | 14/14 |
| report-Q14-8 | 51.82 | 76.53 | 51.78 | 1.01× | 1.49× | 9/14 | 14/14 |
| report-Q15-8 | 56.75 | 63.71 | 56.68 | 1.02× | 1.12× | 9/14 | 12/14 |
| top8 | 35.29 | 40.30 | 34.83 | 1.01× | 1.13× | 8/14 | 13/14 |
| phrases8 | 30.77 | 36.89 | 31.99 | 0.98× | 1.17× | 2/14 | 12/14 |

[layout46](layout46.csv)

