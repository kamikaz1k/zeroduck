### v45 versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| top8 | 31.96 | 42.34 | 35.55 | 0.91× | 1.17× | 1/12 | 11/12 |
| phrases8 | 26.69 | 37.30 | 29.70 | 0.89× | 1.24× | 0/12 | 12/12 |
| users8 | 9.18 | 22.83 | 9.10 | 1.00× | 2.59× | 6/12 | 11/12 |
| report-Q15-8 | 50.67 | 59.88 | 54.21 | 0.91× | 1.06× | 0/12 | 9/12 |
| report-Q14-8 | 45.29 | 81.75 | 49.30 | 0.92× | 1.60× | 3/12 | 12/12 |
| report-Q11-8 | 8.18 | 12.98 | 9.01 | 0.89× | 1.42× | 2/12 | 12/12 |
| report-Q9-8 | 23.71 | 33.05 | 26.16 | 0.89× | 1.21× | 0/12 | 9/12 |
| NYC taxi | 10.12 | 29.50 | 10.12 | 1.00× | 2.89× | 4/12 | 12/12 |
| Hits regions | 7.07 | 12.47 | 5.42 | 1.08× | 2.21× | 9/12 | 12/12 |
| Q2 count | 4.11 | 29.30 | 4.20 | 1.03× | 7.47× | 7/12 | 12/12 |
| Q38 Title ranking | 13.62 | 37.72 | 13.10 | 1.04× | 2.88× | 9/12 | 12/12 |
| Q37 URL ranking | 25.02 | 54.95 | 25.57 | 0.98× | 2.13× | 3/12 | 12/12 |
| find-url | 34.74 | 114.94 | 42.03 | 0.82× | 2.75× | 0/12 | 12/12 |
| find-title | 52.93 | 261.92 | 56.11 | 0.95× | 4.73× | 2/12 | 12/12 |
| Model nonempty | 0.96 | 4.86 | 0.93 | 1.02× | 4.61× | 8/12 | 12/12 |
| Title nonempty | 53.57 | 85.47 | 38.40 | 1.33× | 2.21× | 12/12 | 12/12 |
| URL nonempty | 23.43 | 45.97 | 10.23 | 2.21× | 4.44× | 12/12 | 12/12 |

[page47-b](page47-b.csv)

