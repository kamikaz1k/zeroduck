### keys-tier versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| composite-wide | 28.31 | 18.23 | 28.80 | 0.95× | 0.62× | 5/14 | 1/14 |
| composite-hot | 5.51 | 7.51 | 5.70 | 0.94× | 1.33× | 3/14 | 14/14 |
| composite-sparse | 6.40 | 6.70 | 6.52 | 0.98× | 0.98× | 6/14 | 6/14 |
| composite-one | 20.20 | 18.84 | 19.71 | 1.03× | 0.90× | 10/14 | 4/14 |
| distinct-wide | 14.69 | 18.77 | 14.79 | 1.09× | 1.42× | 9/14 | 14/14 |
| self-spread-group | 12.62 | 19.62 | 12.58 | 1.01× | 1.40× | 9/14 | 14/14 |
| self-many-exact | 31.43 | 36.75 | 27.16 | 1.14× | 1.34× | 12/14 | 13/14 |
| self-dict-group | 4.54 | 7.13 | 4.21 | 1.02× | 1.64× | 8/14 | 14/14 |
| self-many-group | 47.84 | 44.80 | 43.18 | 1.02× | 0.95× | 7/14 | 4/14 |
| spread-dense-NONE-group | 16.90 | 21.92 | 15.93 | 1.03× | 1.34× | 11/14 | 14/14 |
| many-sparse-SNAPPY-group | 18.75 | 18.41 | 18.10 | 1.05× | 1.00× | 14/14 | 7/14 |
| Q37 URL ranking | 28.92 | 61.83 | 29.63 | 0.99× | 2.22× | 7/14 | 14/14 |
| Q38 Title ranking | 13.62 | 34.75 | 13.34 | 0.99× | 2.60× | 5/14 | 14/14 |
| report-Q14-8 | 51.82 | 76.53 | 51.54 | 1.00× | 1.48× | 7/14 | 14/14 |
| report-Q15-8 | 56.75 | 63.71 | 58.70 | 0.99× | 1.06× | 5/14 | 9/14 |
| top8 | 35.29 | 40.30 | 34.91 | 1.01× | 1.15× | 8/14 | 14/14 |
| phrases8 | 30.77 | 36.89 | 31.25 | 0.99× | 1.18× | 3/14 | 14/14 |

[layout46](layout46.csv)

