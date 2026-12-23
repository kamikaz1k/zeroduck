### keys-peek versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| composite-wide | 28.31 | 18.23 | 35.06 | 0.79× | 0.50× | 1/14 | 0/14 |
| composite-hot | 5.51 | 7.51 | 5.31 | 1.03× | 1.43× | 8/14 | 13/14 |
| composite-sparse | 6.40 | 6.70 | 6.39 | 0.95× | 1.01× | 6/14 | 7/14 |
| composite-one | 20.20 | 18.84 | 18.94 | 1.08× | 0.96× | 12/14 | 6/14 |
| distinct-wide | 14.69 | 18.77 | 16.03 | 0.87× | 1.21× | 4/14 | 11/14 |
| self-spread-group | 12.62 | 19.62 | 11.85 | 1.07× | 1.47× | 10/14 | 14/14 |
| self-many-exact | 31.43 | 36.75 | 26.56 | 1.16× | 1.36× | 11/14 | 13/14 |
| self-dict-group | 4.54 | 7.13 | 4.35 | 1.02× | 1.66× | 7/14 | 14/14 |
| self-many-group | 47.84 | 44.80 | 43.65 | 1.02× | 0.96× | 7/14 | 6/14 |
| spread-dense-NONE-group | 16.90 | 21.92 | 16.42 | 1.05× | 1.36× | 11/14 | 14/14 |
| many-sparse-SNAPPY-group | 18.75 | 18.41 | 17.83 | 1.06× | 0.97× | 11/14 | 5/14 |
| Q37 URL ranking | 28.92 | 61.83 | 27.87 | 1.05× | 2.26× | 9/14 | 14/14 |
| Q38 Title ranking | 13.62 | 34.75 | 13.52 | 1.00× | 2.55× | 7/14 | 14/14 |
| report-Q14-8 | 51.82 | 76.53 | 52.36 | 0.99× | 1.47× | 5/14 | 14/14 |
| report-Q15-8 | 56.75 | 63.71 | 57.59 | 1.02× | 1.07× | 8/14 | 9/14 |
| top8 | 35.29 | 40.30 | 35.39 | 1.00× | 1.13× | 7/14 | 14/14 |
| phrases8 | 30.77 | 36.89 | 30.84 | 1.00× | 1.19× | 6/14 | 13/14 |

[layout46](layout46.csv)

