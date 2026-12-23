### page-order versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| URL nonempty | 25.20 | 59.59 | 10.56 | 2.35× | 5.04× | 12/12 | 12/12 |
| Title nonempty | 49.20 | 84.55 | 39.88 | 1.24× | 2.23× | 11/12 | 12/12 |
| Model nonempty | 0.84 | 4.10 | 0.88 | 0.98× | 4.65× | 5/12 | 12/12 |
| find-title | 55.54 | 279.25 | 54.00 | 1.04× | 4.97× | 8/12 | 12/12 |
| find-url | 33.31 | 116.48 | 34.72 | 0.99× | 3.31× | 5/12 | 12/12 |
| Q37 URL ranking | 24.55 | 56.28 | 26.03 | 0.97× | 2.19× | 4/12 | 12/12 |
| Q38 Title ranking | 12.28 | 33.37 | 12.59 | 1.00× | 2.78× | 7/12 | 12/12 |
| Q2 count | 3.62 | 27.79 | 3.49 | 1.00× | 7.99× | 6/12 | 12/12 |
| Hits regions | 3.91 | 8.47 | 3.90 | 1.00× | 2.18× | 7/12 | 12/12 |
| NYC taxi | 9.89 | 28.33 | 9.97 | 1.00× | 2.83× | 5/12 | 12/12 |
| report-Q9-8 | 23.35 | 32.86 | 23.48 | 1.00× | 1.40× | 6/12 | 11/12 |
| report-Q11-8 | 10.42 | 15.32 | 10.95 | 0.98× | 1.44× | 5/12 | 11/12 |
| report-Q14-8 | 49.88 | 92.47 | 52.65 | 0.97× | 1.75× | 6/12 | 12/12 |
| report-Q15-8 | 49.40 | 58.19 | 49.22 | 0.98× | 1.17× | 5/12 | 10/12 |
| users8 | 9.04 | 23.84 | 9.34 | 1.02× | 2.54× | 7/12 | 12/12 |
| phrases8 | 29.33 | 43.20 | 29.49 | 1.00× | 1.46× | 6/12 | 10/12 |
| top8 | 32.81 | 41.53 | 33.50 | 0.95× | 1.23× | 5/12 | 11/12 |

[page47-a](page47-a.csv)

