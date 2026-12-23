### sn-64 versus v36 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v36 | DuckDB | Candidate | vs v36 | vs DuckDB | Wins vs v36 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| URL nonempty | 36.97 | 74.28 | 38.90 | 0.98× | 1.87× | 4/10 | 9/10 |
| Title nonempty | 64.71 | 100.58 | 65.68 | 0.98× | 1.42× | 2/10 | 10/10 |
| find-url | 39.32 | 113.63 | 42.25 | 1.00× | 2.69× | 5/10 | 10/10 |
| URL-dense-SNAPPY-count | 17.60 | 29.05 | 17.71 | 0.99× | 1.56× | 4/10 | 10/10 |
| Title-dense-SNAPPY-count | 32.59 | 56.03 | 32.85 | 1.04× | 1.55× | 9/10 | 10/10 |
| many-dense-SNAPPY-count | 13.60 | 22.45 | 13.15 | 1.05× | 1.71× | 7/10 | 10/10 |
| spread-sparse-SNAPPY-count | 11.12 | 12.06 | 11.63 | 0.91× | 1.08× | 4/10 | 6/10 |
| Q37 URL ranking | 34.28 | 54.91 | 35.52 | 0.99× | 1.60× | 5/10 | 10/10 |
| Q38 Title ranking | 17.38 | 34.46 | 17.49 | 1.00× | 1.97× | 5/10 | 10/10 |
| Model nonempty | 1.00 | 3.96 | 1.02 | 1.02× | 3.68× | 6/10 | 10/10 |
| find-common | 29.40 | 84.78 | 29.25 | 1.01× | 2.88× | 10/10 | 10/10 |
| find-utf8 | 77.94 | 581.96 | 80.58 | 0.99× | 7.29× | 4/10 | 10/10 |
| Q6 distinct phrases | 320.09 | 465.57 | 289.66 | 1.09× | 1.65× | 8/10 | 9/10 |
| Q13 phrase ranking | 406.32 | 473.12 | 377.93 | 0.99× | 1.29× | 5/10 | 8/10 |
| Q21 URL contains | 496.61 | 1523.56 | 433.36 | 1.06× | 3.46× | 6/10 | 10/10 |

[sn-width](sn-width.csv)

