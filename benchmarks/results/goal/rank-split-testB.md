### rank-split versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 456.99 | 532.79 | 422.05 | 1.05× | 1.32× | 7/9 | 7/9 |
| report-Q14-100 | 469.23 | 856.97 | 454.62 | 1.16× | 1.88× | 6/9 | 9/9 |
| Q13 phrase ranking | 293.85 | 381.88 | 265.86 | 1.07× | 1.44× | 8/9 | 9/9 |
| self-spread-group | 12.52 | 17.34 | 12.40 | 1.02× | 1.42× | 7/9 | 9/9 |
| self-many-group | 46.83 | 45.40 | 52.21 | 1.01× | 0.90× | 5/9 | 2/9 |
| self-dict-group | 6.70 | 12.72 | 6.10 | 1.21× | 2.15× | 6/9 | 9/9 |
| many-dense-SNAPPY-group | 73.69 | 41.34 | 69.43 | 1.00× | 0.58× | 5/9 | 0/9 |
| many-dense-NONE-group | 60.89 | 39.92 | 62.65 | 1.00× | 0.63× | 5/9 | 1/9 |
| report-Q15-8 | 55.70 | 58.63 | 57.40 | 0.98× | 1.00× | 3/9 | 4/9 |
| report-Q14-8 | 52.27 | 72.59 | 51.65 | 1.01× | 1.39× | 6/9 | 9/9 |
| Q38 Title ranking | 13.18 | 34.45 | 13.37 | 1.02× | 2.56× | 5/9 | 9/9 |
| Q37 URL ranking | 26.62 | 57.20 | 26.23 | 1.00× | 2.16× | 3/9 | 9/9 |
| phrases8 | 32.44 | 41.62 | 33.40 | 0.97× | 1.25× | 2/9 | 8/9 |
| top8 | 35.56 | 38.13 | 35.71 | 0.98× | 1.06× | 3/9 | 8/9 |

[rank46b](rank46b.csv)

