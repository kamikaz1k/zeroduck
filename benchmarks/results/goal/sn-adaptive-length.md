### sn-adaptive versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| URL nonempty | 10.48 | 49.03 | 10.46 | 1.00× | 4.36× | 5/10 | 10/10 |
| Title nonempty | 37.08 | 85.89 | 37.12 | 0.99× | 2.26× | 2/10 | 10/10 |
| Model nonempty | 0.84 | 3.63 | 0.84 | 1.01× | 4.34× | 5/10 | 10/10 |
| find-url | 40.82 | 124.82 | 39.67 | 1.00× | 3.00× | 4/10 | 10/10 |
| find-title | 55.32 | 257.44 | 56.52 | 0.98× | 4.51× | 2/10 | 10/10 |
| Q37 URL ranking | 27.50 | 59.69 | 26.77 | 1.03× | 2.24× | 7/10 | 10/10 |
| Q38 Title ranking | 17.40 | 42.17 | 16.09 | 1.04× | 2.51× | 6/10 | 10/10 |
| search-labels-pending | 3.91 | 11.59 | 4.57 | 0.97× | 2.80× | 3/10 | 10/10 |
| search-alternating-aac | 4.37 | 64.54 | 4.52 | 0.97× | 14.24× | 1/10 | 10/10 |
| spread-dense-SNAPPY-count | 7.04 | 13.78 | 7.05 | 1.00× | 1.88× | 4/10 | 10/10 |
| many-dense-SNAPPY-count | 8.43 | 16.11 | 8.48 | 0.99× | 1.91× | 3/10 | 10/10 |
| URL-dense-SNAPPY-count | 17.93 | 28.78 | 18.25 | 0.98× | 1.53× | 1/10 | 10/10 |
| Title-sparse-SNAPPY-count | 29.44 | 42.40 | 29.80 | 1.00× | 1.35× | 4/10 | 10/10 |
| self-dict-group | 3.43 | 5.38 | 3.46 | 0.98× | 1.55× | 4/10 | 10/10 |
| self-many-group | 53.32 | 48.26 | 50.17 | 1.11× | 0.94× | 7/10 | 3/10 |
| Q5 distinct users | 136.69 | 338.25 | 115.28 | 1.04× | 3.16× | 6/10 | 10/10 |
| NYC taxi | 10.11 | 29.37 | 10.17 | 1.00× | 2.79× | 5/10 | 10/10 |
| SF10 lineitem | 41.42 | 111.06 | 44.86 | 0.92× | 2.46× | 0/10 | 10/10 |
| Hits regions | 3.91 | 8.18 | 3.97 | 0.98× | 2.06× | 3/10 | 10/10 |
| report-Q9-100 | 251.74 | 448.87 | 257.27 | 1.05× | 1.75× | 6/10 | 10/10 |
| report-Q11-100 | 64.66 | 116.13 | 63.18 | 1.01× | 1.88× | 6/10 | 10/10 |
| Q6 distinct phrases | 247.42 | 402.63 | 260.23 | 0.95× | 1.50× | 4/10 | 10/10 |
| Q13 phrase ranking | 324.52 | 393.27 | 333.99 | 1.02× | 1.37× | 6/10 | 9/10 |
| report-Q14-100 | 443.85 | 818.57 | 448.28 | 1.01× | 1.80× | 6/10 | 10/10 |
| report-Q15-100 | 450.02 | 618.61 | 438.15 | 1.06× | 1.32× | 6/10 | 10/10 |
| Q21 URL contains | 412.81 | 1238.54 | 467.44 | 0.87× | 2.56× | 2/10 | 10/10 |

[snWidths46](snWidths46.csv)

