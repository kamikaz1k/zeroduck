### sn-limitless versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| URL nonempty | 10.48 | 49.03 | 11.91 | 0.89× | 4.09× | 2/10 | 10/10 |
| Title nonempty | 37.08 | 85.89 | 39.57 | 0.94× | 2.17× | 3/10 | 10/10 |
| Model nonempty | 0.84 | 3.63 | 0.82 | 1.03× | 4.37× | 7/10 | 10/10 |
| find-url | 40.82 | 124.82 | 43.40 | 0.93× | 2.75× | 1/10 | 10/10 |
| find-title | 55.32 | 257.44 | 57.39 | 0.96× | 4.41× | 2/10 | 10/10 |
| Q37 URL ranking | 27.50 | 59.69 | 27.57 | 0.96× | 2.13× | 1/10 | 10/10 |
| Q38 Title ranking | 17.40 | 42.17 | 14.59 | 1.00× | 2.70× | 5/10 | 10/10 |
| search-labels-pending | 3.91 | 11.59 | 4.37 | 0.91× | 2.73× | 1/10 | 10/10 |
| search-alternating-aac | 4.37 | 64.54 | 4.45 | 0.99× | 14.54× | 3/10 | 10/10 |
| spread-dense-SNAPPY-count | 7.04 | 13.78 | 7.04 | 1.00× | 1.93× | 4/10 | 10/10 |
| many-dense-SNAPPY-count | 8.43 | 16.11 | 8.39 | 1.01× | 1.85× | 7/10 | 10/10 |
| URL-dense-SNAPPY-count | 17.93 | 28.78 | 19.73 | 0.91× | 1.43× | 0/10 | 10/10 |
| Title-sparse-SNAPPY-count | 29.44 | 42.40 | 31.02 | 0.95× | 1.34× | 2/10 | 10/10 |
| self-dict-group | 3.43 | 5.38 | 3.54 | 0.96× | 1.53× | 3/10 | 10/10 |
| self-many-group | 53.32 | 48.26 | 49.59 | 1.02× | 0.95× | 6/10 | 4/10 |
| Q5 distinct users | 136.69 | 338.25 | 120.14 | 1.04× | 3.07× | 6/10 | 10/10 |
| NYC taxi | 10.11 | 29.37 | 10.57 | 1.01× | 2.79× | 6/10 | 10/10 |
| SF10 lineitem | 41.42 | 111.06 | 41.50 | 1.00× | 2.66× | 2/10 | 10/10 |
| Hits regions | 3.91 | 8.18 | 3.92 | 1.00× | 2.10× | 5/10 | 10/10 |
| report-Q9-100 | 251.74 | 448.87 | 271.04 | 0.93× | 1.83× | 2/10 | 9/10 |
| report-Q11-100 | 64.66 | 116.13 | 67.69 | 0.97× | 1.81× | 3/10 | 10/10 |
| Q6 distinct phrases | 247.42 | 402.63 | 265.98 | 0.95× | 1.66× | 4/10 | 10/10 |
| Q13 phrase ranking | 324.52 | 393.27 | 309.29 | 1.10× | 1.36× | 7/10 | 9/10 |
| report-Q14-100 | 443.85 | 818.57 | 448.72 | 0.99× | 1.79× | 5/10 | 10/10 |
| report-Q15-100 | 450.02 | 618.61 | 442.56 | 1.02× | 1.39× | 6/10 | 10/10 |
| Q21 URL contains | 412.81 | 1238.54 | 512.85 | 0.83× | 2.41× | 1/10 | 10/10 |

[snWidths46](snWidths46.csv)

