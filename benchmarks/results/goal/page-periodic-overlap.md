### page-periodic versus page-order and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | page-order | DuckDB | Candidate | vs page-order | vs DuckDB | Wins vs page-order | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 279.69 | 519.52 | 234.54 | 1.03× | 1.74× | 10/16 | 15/16 |
| Q13 phrase ranking | 262.96 | 474.25 | 272.30 | 1.03× | 1.71× | 9/16 | 15/16 |
| report-Q14-100 | 434.79 | 992.78 | 463.82 | 0.90× | 2.17× | 6/16 | 16/16 |
| report-Q15-100 | 425.75 | 646.51 | 392.21 | 1.09× | 1.60× | 13/16 | 15/16 |
| report-Q9-100 | 224.33 | 433.95 | 257.92 | 0.88× | 1.94× | 6/16 | 14/16 |
| report-Q11-100 | 53.10 | 112.41 | 52.40 | 1.03× | 2.15× | 12/16 | 16/16 |
| Q5 distinct users | 130.64 | 381.56 | 117.62 | 1.05× | 3.03× | 11/16 | 16/16 |
| Q21 URL contains | 366.76 | 1221.51 | 367.15 | 0.98× | 3.39× | 7/16 | 16/16 |
| Hits regions | 5.51 | 11.76 | 5.29 | 1.11× | 2.50× | 12/16 | 16/16 |
| NYC taxi | 10.85 | 31.54 | 10.38 | 1.01× | 2.92× | 10/16 | 16/16 |
| SF10 lineitem | 44.40 | 116.94 | 45.38 | 1.00× | 2.61× | 9/16 | 16/16 |
| Q2 count | 3.27 | 26.39 | 3.50 | 0.94× | 7.64× | 5/16 | 16/16 |
| Q8 grouped count | 3.07 | 27.40 | 2.94 | 0.97× | 9.18× | 6/16 | 16/16 |
| URL nonempty | 10.17 | 46.25 | 10.18 | 1.00× | 4.48× | 8/16 | 16/16 |
| Title nonempty | 36.40 | 81.75 | 37.47 | 0.99× | 2.10× | 8/16 | 16/16 |
| Model nonempty | 1.05 | 4.84 | 1.06 | 1.00× | 4.38× | 8/16 | 16/16 |
| Q37 URL ranking | 27.69 | 58.03 | 29.45 | 0.98× | 2.11× | 6/16 | 16/16 |
| Q38 Title ranking | 15.43 | 36.99 | 14.57 | 0.99× | 2.61× | 7/16 | 16/16 |
| phrases8 | 29.59 | 38.36 | 26.58 | 1.08× | 1.41× | 14/16 | 16/16 |
| top8 | 30.88 | 39.03 | 29.67 | 1.05× | 1.31× | 11/16 | 16/16 |
| report-Q11-8 | 9.10 | 13.56 | 8.54 | 1.07× | 1.56× | 12/16 | 16/16 |
| report-Q14-8 | 49.39 | 79.32 | 45.58 | 1.04× | 1.75× | 11/16 | 16/16 |
| report-Q15-8 | 49.29 | 56.84 | 47.97 | 1.03× | 1.16× | 11/16 | 15/16 |
| Title-dense-SNAPPY-count | 31.18 | 43.76 | 31.41 | 1.01× | 1.38× | 9/16 | 15/16 |
| self-many-group | 49.20 | 47.74 | 52.30 | 0.99× | 0.92× | 6/16 | 4/16 |
| pairs-shuffled | 20.10 | 27.94 | 19.48 | 1.02× | 1.42× | 11/16 | 16/16 |

[sn47-a](sn47-a.csv) · [sn47-b](sn47-b.csv)

