### page-order versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| URL nonempty | 24.33 | 52.95 | 10.46 | 2.27× | 4.51× | 24/24 | 24/24 |
| Title nonempty | 49.61 | 85.28 | 38.86 | 1.26× | 2.20× | 23/24 | 24/24 |
| Model nonempty | 0.91 | 4.26 | 0.92 | 0.98× | 4.59× | 10/24 | 24/24 |
| find-title | 53.73 | 268.47 | 53.12 | 1.01× | 4.95× | 14/24 | 24/24 |
| find-url | 33.88 | 115.88 | 34.88 | 0.97× | 3.23× | 10/24 | 24/24 |
| Q37 URL ranking | 24.83 | 55.31 | 25.89 | 0.98× | 2.19× | 9/24 | 24/24 |
| Q38 Title ranking | 12.85 | 36.06 | 12.82 | 1.00× | 2.73× | 13/24 | 24/24 |
| Q2 count | 3.79 | 28.91 | 3.88 | 1.00× | 7.83× | 11/24 | 24/24 |
| Hits regions | 3.99 | 8.64 | 4.00 | 1.01× | 2.19× | 15/24 | 23/24 |
| NYC taxi | 9.99 | 28.73 | 10.03 | 1.00× | 2.85× | 11/24 | 24/24 |
| report-Q9-8 | 23.50 | 32.86 | 23.48 | 1.00× | 1.38× | 12/24 | 23/24 |
| report-Q11-8 | 8.56 | 14.14 | 8.83 | 1.00× | 1.49× | 12/24 | 23/24 |
| report-Q14-8 | 48.03 | 84.58 | 46.97 | 1.00× | 1.75× | 12/24 | 24/24 |
| report-Q15-8 | 50.13 | 58.41 | 50.03 | 0.98× | 1.16× | 10/24 | 20/24 |
| users8 | 9.14 | 22.91 | 9.18 | 1.01× | 2.56× | 14/24 | 24/24 |
| phrases8 | 27.23 | 40.13 | 27.34 | 1.01× | 1.40× | 13/24 | 22/24 |
| top8 | 31.96 | 42.34 | 33.38 | 0.95× | 1.28× | 10/24 | 22/24 |

[page47-a](page47-a.csv) · [page47-b](page47-b.csv)

