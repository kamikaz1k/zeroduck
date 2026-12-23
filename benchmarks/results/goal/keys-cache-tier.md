### keys-cache versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| composite-wide | 28.31 | 18.23 | 34.58 | 0.82× | 0.51× | 0/14 | 0/14 |
| composite-hot | 5.51 | 7.51 | 5.94 | 0.93× | 1.29× | 2/14 | 12/14 |
| composite-sparse | 6.40 | 6.70 | 6.38 | 0.99× | 0.97× | 6/14 | 6/14 |
| composite-one | 20.20 | 18.84 | 19.20 | 1.07× | 0.92× | 13/14 | 4/14 |
| distinct-wide | 14.69 | 18.77 | 15.98 | 0.93× | 1.41× | 6/14 | 12/14 |
| self-spread-group | 12.62 | 19.62 | 12.02 | 1.05× | 1.49× | 10/14 | 14/14 |
| self-many-exact | 31.43 | 36.75 | 27.68 | 1.16× | 1.37× | 10/14 | 13/14 |
| self-dict-group | 4.54 | 7.13 | 4.25 | 0.96× | 1.63× | 6/14 | 14/14 |
| self-many-group | 47.84 | 44.80 | 43.26 | 0.99× | 0.95× | 7/14 | 6/14 |
| spread-dense-NONE-group | 16.90 | 21.92 | 15.60 | 1.09× | 1.43× | 11/14 | 14/14 |
| many-sparse-SNAPPY-group | 18.75 | 18.41 | 18.37 | 1.06× | 0.98× | 10/14 | 6/14 |
| Q37 URL ranking | 28.92 | 61.83 | 28.22 | 1.07× | 2.28× | 9/14 | 14/14 |
| Q38 Title ranking | 13.62 | 34.75 | 13.78 | 0.97× | 2.53× | 4/14 | 14/14 |
| report-Q14-8 | 51.82 | 76.53 | 53.14 | 0.96× | 1.41× | 6/14 | 11/14 |
| report-Q15-8 | 56.75 | 63.71 | 57.05 | 1.00× | 1.08× | 8/14 | 10/14 |
| top8 | 35.29 | 40.30 | 34.89 | 1.02× | 1.13× | 8/14 | 13/14 |
| phrases8 | 30.77 | 36.89 | 30.68 | 1.00× | 1.19× | 7/14 | 14/14 |

[layout46](layout46.csv)

