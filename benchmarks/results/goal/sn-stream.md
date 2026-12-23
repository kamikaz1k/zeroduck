### sn-stream versus v38 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v38 | DuckDB | Candidate | vs v38 | vs DuckDB | Wins vs v38 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| URL nonempty | 28.09 | 54.40 | 27.71 | 1.01× | 1.96× | 6/8 | 8/8 |
| Title nonempty | 47.49 | 78.14 | 49.18 | 1.00× | 1.63× | 4/8 | 8/8 |
| find-url | 38.82 | 112.04 | 38.62 | 1.01× | 2.90× | 7/8 | 8/8 |
| find-common | 29.77 | 87.70 | 29.04 | 1.01× | 2.96× | 6/8 | 8/8 |
| find-rare | 37.11 | 135.13 | 38.97 | 0.99× | 3.29× | 3/8 | 8/8 |
| Title-dense-SNAPPY-count | 29.39 | 41.14 | 30.12 | 0.98× | 1.34× | 2/8 | 8/8 |
| URL-dense-SNAPPY-count | 17.45 | 26.72 | 17.33 | 1.01× | 1.49× | 5/8 | 8/8 |
| Q37 URL ranking | 35.40 | 52.29 | 35.68 | 0.97× | 1.49× | 3/8 | 8/8 |
| Q38 Title ranking | 16.42 | 33.83 | 16.84 | 1.02× | 2.03× | 5/8 | 8/8 |
| phrases8 | 32.01 | 39.48 | 31.57 | 1.00× | 1.24× | 4/8 | 8/8 |
| top8 | 38.00 | 38.90 | 34.99 | 1.10× | 1.10× | 5/8 | 8/8 |
| Q5 distinct users | 119.17 | 303.49 | 114.29 | 1.00× | 2.69× | 4/8 | 8/8 |
| Q6 distinct phrases | 267.51 | 383.28 | 305.38 | 0.92× | 1.25× | 2/8 | 7/8 |
| Q13 phrase ranking | 324.63 | 438.95 | 316.66 | 1.10× | 1.36× | 6/8 | 8/8 |
| Q21 URL contains | 395.70 | 1157.36 | 404.81 | 0.98× | 2.82× | 3/8 | 8/8 |

[sn-front](sn-front.csv)

