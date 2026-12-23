### page-broadcast versus page-order and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | page-order | DuckDB | Candidate | vs page-order | vs DuckDB | Wins vs page-order | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 279.69 | 519.52 | 260.49 | 1.05× | 1.84× | 9/16 | 15/16 |
| Q13 phrase ranking | 262.96 | 474.25 | 297.86 | 0.99× | 1.51× | 5/16 | 14/16 |
| report-Q14-100 | 434.79 | 992.78 | 508.93 | 0.93× | 1.82× | 6/16 | 16/16 |
| report-Q15-100 | 425.75 | 646.51 | 439.30 | 1.01× | 1.51× | 9/16 | 13/16 |
| report-Q9-100 | 224.33 | 433.95 | 220.10 | 0.98× | 1.81× | 6/16 | 14/16 |
| report-Q11-100 | 53.10 | 112.41 | 54.44 | 1.00× | 2.10× | 9/16 | 16/16 |
| Q5 distinct users | 130.64 | 381.56 | 108.50 | 1.01× | 2.94× | 8/16 | 16/16 |
| Q21 URL contains | 366.76 | 1221.51 | 372.53 | 1.01× | 3.11× | 9/16 | 16/16 |
| Hits regions | 5.51 | 11.76 | 5.24 | 1.07× | 2.55× | 13/16 | 15/16 |
| NYC taxi | 10.85 | 31.54 | 10.13 | 1.02× | 3.10× | 10/16 | 16/16 |
| SF10 lineitem | 44.40 | 116.94 | 47.53 | 0.93× | 2.50× | 6/16 | 16/16 |
| Q2 count | 3.27 | 26.39 | 3.50 | 0.96× | 7.81× | 2/16 | 16/16 |
| Q8 grouped count | 3.07 | 27.40 | 2.98 | 0.96× | 9.14× | 7/16 | 16/16 |
| URL nonempty | 10.17 | 46.25 | 10.23 | 0.99× | 4.49× | 7/16 | 16/16 |
| Title nonempty | 36.40 | 81.75 | 36.38 | 0.99× | 2.09× | 8/16 | 16/16 |
| Model nonempty | 1.05 | 4.84 | 1.07 | 0.96× | 4.73× | 7/16 | 16/16 |
| Q37 URL ranking | 27.69 | 58.03 | 27.17 | 1.00× | 2.16× | 8/16 | 16/16 |
| Q38 Title ranking | 15.43 | 36.99 | 14.29 | 1.04× | 2.64× | 10/16 | 16/16 |
| phrases8 | 29.59 | 38.36 | 27.18 | 1.04× | 1.35× | 13/16 | 14/16 |
| top8 | 30.88 | 39.03 | 29.85 | 1.04× | 1.30× | 13/16 | 16/16 |
| report-Q11-8 | 9.10 | 13.56 | 8.76 | 1.04× | 1.52× | 10/16 | 16/16 |
| report-Q14-8 | 49.39 | 79.32 | 46.10 | 1.02× | 1.73× | 12/16 | 16/16 |
| report-Q15-8 | 49.29 | 56.84 | 50.87 | 1.02× | 1.16× | 9/16 | 12/16 |
| Title-dense-SNAPPY-count | 31.18 | 43.76 | 31.63 | 1.01× | 1.38× | 9/16 | 16/16 |
| self-many-group | 49.20 | 47.74 | 53.51 | 0.91× | 0.93× | 4/16 | 6/16 |
| pairs-shuffled | 20.10 | 27.94 | 19.81 | 1.01× | 1.42× | 10/16 | 16/16 |

[sn47-a](sn47-a.csv) · [sn47-b](sn47-b.csv)

