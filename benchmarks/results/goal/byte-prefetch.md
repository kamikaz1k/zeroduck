### byte-prefetch versus v37 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v37 | DuckDB | Candidate | vs v37 | vs DuckDB | Wins vs v37 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| phrases8 | 54.27 | 36.35 | 49.86 | 1.08× | 0.71× | 6/8 | 1/8 |
| top8 | 64.14 | 43.04 | 54.92 | 1.16× | 0.77× | 7/8 | 0/8 |
| self-many-exact | 77.30 | 40.68 | 52.77 | 1.28× | 0.75× | 7/8 | 0/8 |
| self-many-group | 75.29 | 41.42 | 59.48 | 1.18× | 0.69× | 7/8 | 0/8 |
| self-hot-group | 14.79 | 20.22 | 14.93 | 0.99× | 1.29× | 4/8 | 8/8 |
| self-spread-group | 13.15 | 17.83 | 14.17 | 0.92× | 1.23× | 0/8 | 7/8 |
| rank-SearchPhrase-32 | 97.72 | 113.89 | 91.57 | 1.01× | 1.17× | 4/8 | 5/8 |
| exact-URL-8 | 142.88 | 135.51 | 123.24 | 1.17× | 1.06× | 7/8 | 7/8 |
| exact-Title-8 | 223.61 | 177.47 | 183.03 | 1.22× | 0.99× | 8/8 | 3/8 |
| exact-Referer-8 | 175.62 | 154.50 | 148.83 | 1.16× | 0.95× | 6/8 | 3/8 |
| Q6 distinct phrases | 293.39 | 380.81 | 280.56 | 1.08× | 1.32× | 6/8 | 8/8 |
| Q13 phrase ranking | 332.29 | 376.42 | 325.03 | 1.09× | 1.23× | 5/8 | 7/8 |

[byte-prefetch](byte-prefetch.csv)

