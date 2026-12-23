### sn-narrow versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| URL nonempty | 10.48 | 49.03 | 10.54 | 1.01× | 4.32× | 5/10 | 10/10 |
| Title nonempty | 37.08 | 85.89 | 37.37 | 1.00× | 2.28× | 5/10 | 10/10 |
| Model nonempty | 0.84 | 3.63 | 0.84 | 0.99× | 4.20× | 4/10 | 10/10 |
| find-url | 40.82 | 124.82 | 39.64 | 1.00× | 2.97× | 6/10 | 10/10 |
| find-title | 55.32 | 257.44 | 55.69 | 1.00× | 4.56× | 2/10 | 10/10 |
| Q37 URL ranking | 27.50 | 59.69 | 26.46 | 0.99× | 2.29× | 5/10 | 10/10 |
| Q38 Title ranking | 17.40 | 42.17 | 14.75 | 1.15× | 2.81× | 7/10 | 10/10 |
| search-labels-pending | 3.91 | 11.59 | 3.83 | 1.00× | 3.02× | 5/10 | 10/10 |
| search-alternating-aac | 4.37 | 64.54 | 4.43 | 0.99× | 14.50× | 3/10 | 10/10 |
| spread-dense-SNAPPY-count | 7.04 | 13.78 | 7.31 | 0.96× | 1.81× | 0/10 | 10/10 |
| many-dense-SNAPPY-count | 8.43 | 16.11 | 8.41 | 1.00× | 1.90× | 5/10 | 10/10 |
| URL-dense-SNAPPY-count | 17.93 | 28.78 | 18.07 | 0.99× | 1.54× | 3/10 | 10/10 |
| Title-sparse-SNAPPY-count | 29.44 | 42.40 | 29.57 | 1.00× | 1.39× | 4/10 | 10/10 |
| self-dict-group | 3.43 | 5.38 | 3.57 | 0.96× | 1.56× | 3/10 | 10/10 |
| self-many-group | 53.32 | 48.26 | 52.44 | 1.02× | 0.91× | 7/10 | 4/10 |
| Q5 distinct users | 136.69 | 338.25 | 121.86 | 1.05× | 3.03× | 6/10 | 10/10 |
| NYC taxi | 10.11 | 29.37 | 10.03 | 1.01× | 2.85× | 6/10 | 10/10 |
| SF10 lineitem | 41.42 | 111.06 | 41.71 | 1.00× | 2.66× | 2/10 | 10/10 |
| Hits regions | 3.91 | 8.18 | 3.94 | 0.99× | 2.08× | 4/10 | 10/10 |
| report-Q9-100 | 251.74 | 448.87 | 280.01 | 0.91× | 1.81× | 3/10 | 10/10 |
| report-Q11-100 | 64.66 | 116.13 | 62.44 | 0.99× | 1.87× | 4/10 | 10/10 |
| Q6 distinct phrases | 247.42 | 402.63 | 271.48 | 0.99× | 1.48× | 5/10 | 10/10 |
| Q13 phrase ranking | 324.52 | 393.27 | 348.91 | 0.94× | 1.19× | 3/10 | 9/10 |
| report-Q14-100 | 443.85 | 818.57 | 455.37 | 0.97× | 1.75× | 4/10 | 10/10 |
| report-Q15-100 | 450.02 | 618.61 | 454.97 | 1.03× | 1.38× | 5/10 | 9/10 |
| Q21 URL contains | 412.81 | 1238.54 | 429.29 | 0.96× | 2.74× | 2/10 | 10/10 |

[snWidths46](snWidths46.csv)

