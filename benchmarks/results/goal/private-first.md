### private-bytes versus v42 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v42 | DuckDB | Candidate | vs v42 | vs DuckDB | Wins vs v42 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q37 URL ranking | 23.75 | 56.85 | 25.62 | 0.95× | 2.16× | 3/6 | 5/6 |
| Q38 Title ranking | 12.72 | 34.79 | 12.51 | 1.01× | 2.75× | 4/6 | 6/6 |
| phrases8 | 30.82 | 36.73 | 29.12 | 1.06× | 1.23× | 4/6 | 6/6 |
| top8 | 37.14 | 38.65 | 32.10 | 1.11× | 1.18× | 5/6 | 6/6 |
| self-many-exact | 39.96 | 36.50 | 40.10 | 1.04× | 0.91× | 5/6 | 0/6 |
| self-many-group | 61.17 | 41.73 | 54.12 | 1.04× | 0.77× | 3/6 | 1/6 |
| self-spread-group | 14.03 | 20.57 | 12.55 | 1.03× | 1.51× | 3/6 | 6/6 |
| exact-URL-8 | 133.28 | 135.73 | 111.69 | 1.17× | 1.23× | 6/6 | 6/6 |
| exact-Title-8 | 127.22 | 177.49 | 116.97 | 1.09× | 1.42× | 5/6 | 6/6 |
| exact-Referer-8 | 180.25 | 176.37 | 124.16 | 1.35× | 1.35× | 4/6 | 5/6 |
| many-dense-SNAPPY-group | 74.41 | 48.76 | 74.80 | 1.02× | 0.65× | 4/6 | 0/6 |
| many-sparse-SNAPPY-group | 22.70 | 16.68 | 21.83 | 0.93× | 0.79× | 2/6 | 0/6 |
| URL-dense-SNAPPY-group | 94.87 | 84.50 | 103.63 | 0.91× | 0.78× | 2/6 | 1/6 |
| URL-sparse-SNAPPY-group | 30.87 | 43.19 | 33.44 | 0.98× | 1.38× | 3/6 | 5/6 |
| rank-SearchPhrase-32 | 78.96 | 94.99 | 70.35 | 1.13× | 1.28× | 5/6 | 5/6 |
| Q6 distinct phrases | 265.87 | 373.18 | 259.14 | 1.06× | 1.44× | 5/6 | 6/6 |
| Q13 phrase ranking | 312.17 | 411.54 | 281.91 | 1.10× | 1.44× | 4/6 | 6/6 |

[private-first](private-first.csv)

