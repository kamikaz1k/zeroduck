### slot-second versus v39 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v39 | DuckDB | Candidate | vs v39 | vs DuckDB | Wins vs v39 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q37 URL ranking | 38.95 | 57.27 | 39.38 | 1.02× | 1.44× | 5/8 | 8/8 |
| Q38 Title ranking | 17.47 | 33.46 | 16.97 | 1.01× | 1.97× | 5/8 | 8/8 |
| phrases8 | 35.85 | 45.08 | 38.38 | 1.00× | 1.11× | 4/8 | 7/8 |
| top8 | 39.05 | 47.83 | 37.20 | 1.04× | 1.21× | 6/8 | 8/8 |
| self-many-exact | 60.06 | 52.26 | 78.18 | 0.77× | 0.68× | 1/8 | 1/8 |
| self-many-group | 62.16 | 46.85 | 69.74 | 0.88× | 0.64× | 1/8 | 0/8 |
| self-spread-group | 15.08 | 20.63 | 15.59 | 0.98× | 1.36× | 3/8 | 8/8 |
| exact-URL-8 | 136.90 | 152.61 | 135.36 | 0.96× | 1.08× | 4/8 | 5/8 |
| exact-Referer-8 | 139.90 | 164.33 | 149.55 | 1.01× | 1.07× | 4/8 | 5/8 |
| Q6 distinct phrases | 293.29 | 391.38 | 274.61 | 1.07× | 1.41× | 5/8 | 8/8 |
| Q13 phrase ranking | 329.57 | 417.38 | 319.12 | 1.03× | 1.30× | 5/8 | 7/8 |

[slot-second](slot-second.csv)

