### page-periodic versus page-order and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | page-order | DuckDB | Candidate | vs page-order | vs DuckDB | Wins vs page-order | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 230.51 | 381.46 | 218.46 | 1.03× | 1.71× | 6/8 | 7/8 |
| Q13 phrase ranking | 247.32 | 420.63 | 233.08 | 1.03× | 1.79× | 6/8 | 8/8 |
| report-Q14-100 | 435.43 | 1150.66 | 441.00 | 0.90× | 2.33× | 2/8 | 8/8 |
| report-Q15-100 | 404.67 | 654.60 | 374.74 | 1.04× | 1.56× | 7/8 | 8/8 |
| report-Q9-100 | 224.33 | 417.18 | 239.88 | 0.94× | 1.76× | 4/8 | 7/8 |
| report-Q11-100 | 53.03 | 112.41 | 52.59 | 1.02× | 2.16× | 6/8 | 8/8 |
| Q5 distinct users | 126.88 | 363.31 | 116.92 | 1.08× | 2.99× | 5/8 | 8/8 |
| Q21 URL contains | 398.19 | 1259.30 | 364.82 | 0.98× | 3.38× | 4/8 | 8/8 |
| Hits regions | 6.27 | 15.84 | 5.57 | 1.13× | 3.07× | 6/8 | 8/8 |
| NYC taxi | 15.16 | 39.45 | 10.96 | 1.09× | 3.19× | 7/8 | 8/8 |
| SF10 lineitem | 46.97 | 136.02 | 48.14 | 1.00× | 2.62× | 5/8 | 8/8 |
| Q2 count | 3.27 | 26.08 | 3.50 | 0.95× | 7.64× | 3/8 | 8/8 |
| Q8 grouped count | 2.88 | 26.84 | 2.88 | 0.97× | 9.08× | 3/8 | 8/8 |
| URL nonempty | 10.17 | 48.39 | 10.50 | 0.97× | 4.48× | 2/8 | 8/8 |
| Title nonempty | 38.69 | 85.43 | 41.38 | 0.97× | 2.05× | 4/8 | 8/8 |
| Model nonempty | 0.90 | 4.04 | 0.92 | 1.00× | 4.58× | 5/8 | 8/8 |
| Q37 URL ranking | 28.32 | 53.60 | 26.84 | 1.04× | 2.18× | 4/8 | 8/8 |
| Q38 Title ranking | 16.26 | 42.43 | 16.15 | 0.98× | 2.42× | 3/8 | 8/8 |
| phrases8 | 27.13 | 37.97 | 25.26 | 1.05× | 1.43× | 6/8 | 8/8 |
| top8 | 30.75 | 39.54 | 29.40 | 1.04× | 1.35× | 5/8 | 8/8 |
| report-Q11-8 | 9.41 | 13.85 | 8.41 | 1.10× | 1.60× | 6/8 | 8/8 |
| report-Q14-8 | 45.34 | 73.64 | 44.03 | 1.03× | 1.72× | 5/8 | 8/8 |
| report-Q15-8 | 48.53 | 55.42 | 47.40 | 1.03× | 1.17× | 6/8 | 8/8 |
| Title-dense-SNAPPY-count | 30.50 | 44.67 | 30.78 | 1.02× | 1.38× | 5/8 | 7/8 |
| self-many-group | 42.93 | 46.61 | 42.76 | 1.00× | 0.95× | 4/8 | 3/8 |
| pairs-shuffled | 20.10 | 27.57 | 19.39 | 1.02× | 1.40× | 6/8 | 8/8 |

[sn47-a](sn47-a.csv)

