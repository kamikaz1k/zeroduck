### rank-split versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| top8 | 36.03 | 41.29 | 37.44 | 0.96× | 1.08× | 2/9 | 7/9 |
| phrases8 | 30.47 | 35.52 | 30.98 | 0.99× | 1.18× | 4/9 | 8/9 |
| Q37 URL ranking | 31.53 | 58.29 | 27.42 | 1.04× | 2.11× | 6/9 | 8/9 |
| Q38 Title ranking | 12.81 | 34.55 | 12.47 | 0.99× | 2.66× | 4/9 | 9/9 |
| report-Q14-8 | 56.77 | 82.83 | 55.90 | 1.09× | 1.42× | 6/9 | 9/9 |
| report-Q15-8 | 55.81 | 61.57 | 55.73 | 1.01× | 1.09× | 5/9 | 7/9 |
| many-dense-NONE-group | 60.60 | 39.70 | 62.75 | 1.00× | 0.65× | 5/9 | 0/9 |
| many-dense-SNAPPY-group | 63.86 | 42.73 | 64.25 | 0.98× | 0.62× | 3/9 | 0/9 |
| self-dict-group | 3.62 | 5.67 | 3.65 | 0.99× | 1.61× | 4/9 | 9/9 |
| self-many-group | 41.92 | 39.37 | 41.77 | 1.00× | 0.95× | 4/9 | 0/9 |
| self-spread-group | 14.42 | 19.38 | 14.09 | 1.02× | 1.45× | 6/9 | 9/9 |
| Q13 phrase ranking | 291.42 | 390.79 | 273.21 | 1.05× | 1.36× | 6/9 | 6/9 |
| report-Q14-100 | 468.83 | 928.74 | 433.71 | 1.01× | 2.00× | 5/9 | 9/9 |
| report-Q15-100 | 453.92 | 622.41 | 441.06 | 1.02× | 1.28× | 5/9 | 7/9 |

[rank46a](rank46a.csv)

