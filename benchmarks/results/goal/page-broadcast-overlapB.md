### page-broadcast versus page-order and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | page-order | DuckDB | Candidate | vs page-order | vs DuckDB | Wins vs page-order | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-shuffled | 20.18 | 28.31 | 19.55 | 1.01× | 1.43× | 5/8 | 8/8 |
| self-many-group | 54.27 | 48.82 | 61.44 | 0.89× | 0.68× | 2/8 | 2/8 |
| Title-dense-SNAPPY-count | 31.26 | 43.43 | 31.98 | 0.98× | 1.37× | 3/8 | 8/8 |
| report-Q15-8 | 55.53 | 59.42 | 63.38 | 1.04× | 0.98× | 4/8 | 4/8 |
| report-Q14-8 | 50.53 | 89.69 | 47.07 | 1.03× | 1.82× | 7/8 | 8/8 |
| report-Q11-8 | 8.91 | 13.23 | 8.97 | 1.00× | 1.44× | 4/8 | 8/8 |
| top8 | 31.12 | 39.03 | 29.79 | 1.05× | 1.30× | 8/8 | 8/8 |
| phrases8 | 29.64 | 38.36 | 28.57 | 1.03× | 1.31× | 6/8 | 7/8 |
| Q38 Title ranking | 13.94 | 36.18 | 13.73 | 1.04× | 2.64× | 5/8 | 8/8 |
| Q37 URL ranking | 27.69 | 58.56 | 27.39 | 0.99× | 2.16× | 4/8 | 8/8 |
| Model nonempty | 1.11 | 5.45 | 1.16 | 1.00× | 4.83× | 4/8 | 8/8 |
| Title nonempty | 36.21 | 79.30 | 35.97 | 1.00× | 2.15× | 5/8 | 8/8 |
| URL nonempty | 10.17 | 45.41 | 10.23 | 0.99× | 4.39× | 3/8 | 8/8 |
| Q8 grouped count | 3.56 | 30.92 | 3.04 | 1.01× | 9.71× | 4/8 | 8/8 |
| Q2 count | 3.36 | 27.09 | 3.70 | 0.96× | 8.21× | 1/8 | 8/8 |
| SF10 lineitem | 44.40 | 114.38 | 46.71 | 0.94× | 2.57× | 3/8 | 8/8 |
| NYC taxi | 9.98 | 30.09 | 9.91 | 1.01× | 3.00× | 5/8 | 8/8 |
| Hits regions | 5.27 | 10.78 | 4.51 | 1.13× | 2.42× | 8/8 | 8/8 |
| Q21 URL contains | 361.41 | 1200.73 | 363.60 | 1.02× | 3.27× | 6/8 | 8/8 |
| Q5 distinct users | 130.64 | 381.56 | 103.06 | 1.06× | 3.15× | 5/8 | 8/8 |
| report-Q11-100 | 55.49 | 113.44 | 53.34 | 1.02× | 2.13× | 6/8 | 8/8 |
| report-Q9-100 | 224.53 | 477.25 | 226.55 | 0.92× | 1.91× | 2/8 | 7/8 |
| report-Q15-100 | 495.54 | 632.96 | 473.95 | 1.01× | 1.51× | 5/8 | 7/8 |
| report-Q14-100 | 425.13 | 922.97 | 510.89 | 0.99× | 1.71× | 3/8 | 8/8 |
| Q13 phrase ranking | 309.98 | 493.44 | 375.06 | 0.99× | 1.23× | 2/8 | 6/8 |
| Q6 distinct phrases | 350.36 | 630.81 | 279.55 | 1.06× | 2.28× | 6/8 | 7/8 |

[sn47-b](sn47-b.csv)

