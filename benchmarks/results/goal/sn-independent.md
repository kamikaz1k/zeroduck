### sn-independent versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| URL nonempty | 14.36 | 80.72 | 14.69 | 0.98× | 5.51× | 3/8 | 8/8 |
| Title nonempty | 45.36 | 104.34 | 42.98 | 0.90× | 2.19× | 2/8 | 8/8 |
| find-url | 54.24 | 145.21 | 51.02 | 1.07× | 3.16× | 5/8 | 8/8 |
| find-common | 32.45 | 94.10 | 32.99 | 1.03× | 2.88× | 5/8 | 8/8 |
| find-rare | 50.57 | 146.50 | 45.37 | 0.99× | 3.34× | 4/8 | 8/8 |
| Title-dense-SNAPPY-count | 38.89 | 56.54 | 37.36 | 0.95× | 1.45× | 2/8 | 7/8 |
| URL-dense-SNAPPY-count | 22.42 | 32.09 | 21.27 | 1.05× | 1.50× | 6/8 | 8/8 |
| Q37 URL ranking | 29.05 | 62.90 | 32.45 | 0.92× | 2.02× | 2/8 | 7/8 |
| Q38 Title ranking | 12.98 | 33.39 | 13.79 | 0.90× | 2.30× | 2/8 | 8/8 |
| phrases8 | 36.55 | 41.30 | 35.88 | 1.01× | 1.15× | 4/8 | 7/8 |
| top8 | 57.10 | 55.42 | 49.46 | 1.08× | 1.09× | 5/8 | 6/8 |
| Q5 distinct users | 128.15 | 380.45 | 142.65 | 1.21× | 2.78× | 5/8 | 8/8 |
| Q6 distinct phrases | 403.25 | 868.75 | 627.89 | 0.65× | 1.46× | 3/8 | 5/8 |
| Q13 phrase ranking | 325.54 | 466.41 | 351.57 | 0.98× | 1.30× | 4/8 | 7/8 |
| Q21 URL contains | 505.30 | 1632.23 | 650.46 | 1.03× | 2.63× | 4/8 | 8/8 |

[sn-wide46](sn-wide46.csv)

