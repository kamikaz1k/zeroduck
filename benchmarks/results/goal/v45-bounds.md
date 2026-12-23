### v45 versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| URL nonempty | 24.33 | 52.95 | 10.46 | 2.14× | 4.56× | 24/24 | 23/24 |
| Title nonempty | 49.61 | 85.28 | 39.37 | 1.25× | 2.14× | 23/24 | 24/24 |
| Model nonempty | 0.91 | 4.26 | 0.91 | 1.01× | 4.78× | 15/24 | 24/24 |
| find-title | 53.73 | 268.47 | 56.41 | 0.95× | 4.70× | 6/24 | 24/24 |
| find-url | 33.88 | 115.88 | 40.40 | 0.84× | 2.79× | 1/24 | 24/24 |
| Q37 URL ranking | 24.83 | 55.31 | 25.35 | 0.98× | 2.17× | 8/24 | 24/24 |
| Q38 Title ranking | 12.85 | 36.06 | 12.48 | 1.03× | 2.85× | 18/24 | 24/24 |
| Q2 count | 3.79 | 28.91 | 3.84 | 1.00× | 7.75× | 12/24 | 24/24 |
| Hits regions | 3.99 | 8.64 | 4.01 | 1.00× | 2.17× | 13/24 | 24/24 |
| NYC taxi | 9.99 | 28.73 | 9.98 | 1.00× | 2.82× | 9/24 | 24/24 |
| report-Q9-8 | 23.50 | 32.86 | 25.83 | 0.89× | 1.23× | 1/24 | 21/24 |
| report-Q11-8 | 8.56 | 14.14 | 9.37 | 0.89× | 1.42× | 8/24 | 24/24 |
| report-Q14-8 | 48.03 | 84.58 | 55.10 | 0.92× | 1.53× | 5/24 | 24/24 |
| report-Q15-8 | 50.13 | 58.41 | 53.67 | 0.91× | 1.07× | 2/24 | 20/24 |
| users8 | 9.14 | 22.91 | 9.29 | 1.00× | 2.57× | 12/24 | 23/24 |
| phrases8 | 27.23 | 40.13 | 32.60 | 0.86× | 1.24× | 2/24 | 21/24 |
| top8 | 31.96 | 42.34 | 36.72 | 0.90× | 1.15× | 3/24 | 17/24 |

[page47-a](page47-a.csv) · [page47-b](page47-b.csv)

