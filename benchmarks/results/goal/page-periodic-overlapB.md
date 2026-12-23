### page-periodic versus page-order and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | page-order | DuckDB | Candidate | vs page-order | vs DuckDB | Wins vs page-order | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-shuffled | 20.18 | 28.31 | 19.49 | 1.04× | 1.44× | 5/8 | 8/8 |
| self-many-group | 54.27 | 48.82 | 66.18 | 0.84× | 0.67× | 2/8 | 1/8 |
| Title-dense-SNAPPY-count | 31.26 | 43.43 | 31.64 | 1.00× | 1.38× | 4/8 | 8/8 |
| report-Q15-8 | 55.53 | 59.42 | 51.39 | 1.07× | 1.13× | 5/8 | 7/8 |
| report-Q14-8 | 50.53 | 89.69 | 46.44 | 1.07× | 1.77× | 6/8 | 8/8 |
| report-Q11-8 | 8.91 | 13.23 | 8.67 | 1.04× | 1.50× | 6/8 | 8/8 |
| top8 | 31.12 | 39.03 | 29.93 | 1.05× | 1.31× | 6/8 | 8/8 |
| phrases8 | 29.64 | 38.36 | 27.24 | 1.10× | 1.39× | 8/8 | 8/8 |
| Q38 Title ranking | 13.94 | 36.18 | 13.86 | 1.02× | 2.64× | 4/8 | 8/8 |
| Q37 URL ranking | 27.69 | 58.56 | 30.09 | 0.95× | 1.97× | 2/8 | 8/8 |
| Model nonempty | 1.11 | 5.45 | 1.27 | 0.92× | 4.24× | 3/8 | 8/8 |
| Title nonempty | 36.21 | 79.30 | 36.58 | 0.99× | 2.15× | 4/8 | 8/8 |
| URL nonempty | 10.17 | 45.41 | 10.09 | 1.00× | 4.49× | 6/8 | 8/8 |
| Q8 grouped count | 3.56 | 30.92 | 3.24 | 0.98× | 9.46× | 3/8 | 8/8 |
| Q2 count | 3.36 | 27.09 | 3.59 | 0.89× | 7.42× | 2/8 | 8/8 |
| SF10 lineitem | 44.40 | 114.38 | 45.12 | 0.99× | 2.55× | 4/8 | 8/8 |
| NYC taxi | 9.98 | 30.09 | 10.23 | 0.98× | 2.86× | 3/8 | 8/8 |
| Hits regions | 5.27 | 10.78 | 4.98 | 1.11× | 2.35× | 6/8 | 8/8 |
| Q21 URL contains | 361.41 | 1200.73 | 367.15 | 0.98× | 3.39× | 3/8 | 8/8 |
| Q5 distinct users | 130.64 | 381.56 | 118.06 | 1.05× | 3.10× | 6/8 | 8/8 |
| report-Q11-100 | 55.49 | 113.44 | 52.06 | 1.06× | 2.15× | 6/8 | 8/8 |
| report-Q9-100 | 224.53 | 477.25 | 275.63 | 0.85× | 2.14× | 2/8 | 7/8 |
| report-Q15-100 | 495.54 | 632.96 | 401.20 | 1.23× | 1.66× | 6/8 | 7/8 |
| report-Q14-100 | 425.13 | 922.97 | 478.84 | 0.96× | 2.03× | 4/8 | 8/8 |
| Q13 phrase ranking | 309.98 | 493.44 | 341.91 | 0.96× | 1.56× | 3/8 | 7/8 |
| Q6 distinct phrases | 350.36 | 630.81 | 325.38 | 1.09× | 1.91× | 4/8 | 8/8 |

[sn47-b](sn47-b.csv)

