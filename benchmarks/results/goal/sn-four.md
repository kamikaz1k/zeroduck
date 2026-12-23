### sn-four versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| URL nonempty | 14.36 | 80.72 | 18.22 | 0.78× | 4.52× | 2/8 | 7/8 |
| Title nonempty | 45.36 | 104.34 | 42.08 | 1.02× | 2.18× | 5/8 | 8/8 |
| find-url | 54.24 | 145.21 | 47.40 | 1.00× | 2.89× | 5/8 | 8/8 |
| find-common | 32.45 | 94.10 | 33.06 | 0.96× | 2.95× | 3/8 | 8/8 |
| find-rare | 50.57 | 146.50 | 43.78 | 1.02× | 3.44× | 5/8 | 8/8 |
| Title-dense-SNAPPY-count | 38.89 | 56.54 | 38.05 | 0.96× | 1.31× | 3/8 | 7/8 |
| URL-dense-SNAPPY-count | 22.42 | 32.09 | 21.65 | 1.08× | 1.52× | 4/8 | 8/8 |
| Q37 URL ranking | 29.05 | 62.90 | 32.65 | 0.86× | 1.91× | 3/8 | 8/8 |
| Q38 Title ranking | 12.98 | 33.39 | 12.81 | 1.02× | 2.63× | 5/8 | 8/8 |
| phrases8 | 36.55 | 41.30 | 39.73 | 0.95× | 1.15× | 2/8 | 7/8 |
| top8 | 57.10 | 55.42 | 77.60 | 0.90× | 0.85× | 2/8 | 3/8 |
| Q5 distinct users | 128.15 | 380.45 | 137.73 | 0.91× | 2.71× | 3/8 | 7/8 |
| Q6 distinct phrases | 403.25 | 868.75 | 415.09 | 1.18× | 2.22× | 5/8 | 6/8 |
| Q13 phrase ranking | 325.54 | 466.41 | 364.84 | 1.01× | 1.51× | 5/8 | 7/8 |
| Q21 URL contains | 505.30 | 1632.23 | 493.72 | 1.01× | 3.07× | 4/8 | 7/8 |

[sn-wide46](sn-wide46.csv)

