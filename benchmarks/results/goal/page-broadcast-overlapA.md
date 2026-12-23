### page-broadcast versus page-order and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | page-order | DuckDB | Candidate | vs page-order | vs DuckDB | Wins vs page-order | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 230.51 | 381.46 | 245.86 | 0.95× | 1.55× | 3/8 | 8/8 |
| Q13 phrase ranking | 247.32 | 420.63 | 271.75 | 0.98× | 1.60× | 3/8 | 8/8 |
| report-Q14-100 | 435.43 | 1150.66 | 505.84 | 0.86× | 2.15× | 3/8 | 8/8 |
| report-Q15-100 | 404.67 | 654.60 | 421.25 | 0.99× | 1.51× | 4/8 | 6/8 |
| report-Q9-100 | 224.33 | 417.18 | 218.29 | 1.04× | 1.81× | 4/8 | 7/8 |
| report-Q11-100 | 53.03 | 112.41 | 55.06 | 0.97× | 2.08× | 3/8 | 8/8 |
| Q5 distinct users | 126.88 | 363.31 | 126.14 | 0.86× | 2.81× | 3/8 | 8/8 |
| Q21 URL contains | 398.19 | 1259.30 | 508.88 | 0.93× | 2.69× | 3/8 | 8/8 |
| Hits regions | 6.27 | 15.84 | 5.45 | 1.05× | 2.82× | 5/8 | 7/8 |
| NYC taxi | 15.16 | 39.45 | 11.43 | 1.06× | 3.20× | 5/8 | 8/8 |
| SF10 lineitem | 46.97 | 136.02 | 48.35 | 0.93× | 2.46× | 3/8 | 8/8 |
| Q2 count | 3.27 | 26.08 | 3.45 | 0.97× | 7.47× | 1/8 | 8/8 |
| Q8 grouped count | 2.88 | 26.84 | 2.94 | 0.96× | 9.11× | 3/8 | 8/8 |
| URL nonempty | 10.17 | 48.39 | 10.25 | 0.99× | 4.62× | 4/8 | 8/8 |
| Title nonempty | 38.69 | 85.43 | 40.78 | 0.92× | 2.02× | 3/8 | 8/8 |
| Model nonempty | 0.90 | 4.04 | 0.95 | 0.93× | 4.48× | 3/8 | 8/8 |
| Q37 URL ranking | 28.32 | 53.60 | 24.88 | 1.00× | 2.18× | 4/8 | 8/8 |
| Q38 Title ranking | 16.26 | 42.43 | 15.06 | 1.06× | 2.64× | 5/8 | 8/8 |
| phrases8 | 27.13 | 37.97 | 25.84 | 1.04× | 1.48× | 7/8 | 7/8 |
| top8 | 30.75 | 39.54 | 30.49 | 1.03× | 1.32× | 5/8 | 8/8 |
| report-Q11-8 | 9.41 | 13.85 | 8.67 | 1.08× | 1.60× | 6/8 | 8/8 |
| report-Q14-8 | 45.34 | 73.64 | 44.64 | 1.01× | 1.65× | 5/8 | 8/8 |
| report-Q15-8 | 48.53 | 55.42 | 47.57 | 1.02× | 1.17× | 5/8 | 8/8 |
| Title-dense-SNAPPY-count | 30.50 | 44.67 | 30.30 | 1.04× | 1.42× | 6/8 | 8/8 |
| self-many-group | 42.93 | 46.61 | 44.39 | 0.97× | 1.00× | 2/8 | 4/8 |
| pairs-shuffled | 20.10 | 27.57 | 19.83 | 1.01× | 1.39× | 5/8 | 8/8 |

[sn47-a](sn47-a.csv)

