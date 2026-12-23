### byte-middle versus byte-prefetch and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | byte-prefetch | DuckDB | Candidate | vs byte-prefetch | vs DuckDB | Wins vs byte-prefetch | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| phrases8 | 50.05 | 37.22 | 51.57 | 0.95× | 0.70× | 1/8 | 0/8 |
| top8 | 53.75 | 40.67 | 55.96 | 0.95× | 0.72× | 1/8 | 0/8 |
| Q37 URL ranking | 34.26 | 52.85 | 43.27 | 0.79× | 1.22× | 1/8 | 8/8 |
| Q38 Title ranking | 16.16 | 31.83 | 22.17 | 0.72× | 1.41× | 0/8 | 8/8 |
| self-spread-group | 19.35 | 18.73 | 19.25 | 1.03× | 0.99× | 5/8 | 2/8 |
| self-many-exact | 48.45 | 37.60 | 34.86 | 1.44× | 1.02× | 7/8 | 4/8 |
| self-many-group | 58.22 | 39.70 | 43.19 | 1.36× | 0.91× | 7/8 | 0/8 |
| exact-URL-8 | 127.32 | 143.74 | 118.31 | 1.07× | 1.21× | 7/8 | 8/8 |
| exact-Referer-8 | 147.93 | 142.13 | 142.38 | 1.03× | 0.99× | 6/8 | 3/8 |
| exact-SearchPhrase-32 | 74.49 | 84.94 | 70.55 | 1.06× | 1.23× | 8/8 | 8/8 |
| rank-SearchPhrase-32 | 84.66 | 96.43 | 80.59 | 1.05× | 1.15× | 6/8 | 7/8 |
| Q6 distinct phrases | 278.37 | 425.78 | 263.21 | 1.11× | 1.61× | 5/8 | 8/8 |
| Q13 phrase ranking | 327.80 | 395.36 | 300.17 | 1.12× | 1.37× | 6/8 | 7/8 |

[byte-flat](byte-flat.csv)

