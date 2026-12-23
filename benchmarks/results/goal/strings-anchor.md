### key-spans versus v35 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v35 | DuckDB | Candidate | vs v35 | vs DuckDB | Wins vs v35 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| self-hot-group | 17.86 | 21.07 | 18.15 | 1.03× | 1.25× | 6/10 | 9/10 |
| self-spread-group | 13.26 | 17.89 | 12.67 | 1.05× | 1.43× | 10/10 | 10/10 |
| self-many-group | 94.14 | 41.49 | 78.78 | 1.29× | 0.60× | 8/10 | 0/10 |
| self-dict-group | 3.58 | 5.51 | 3.54 | 1.02× | 1.51× | 5/10 | 10/10 |
| many-dense-NONE-group | 97.90 | 44.05 | 107.46 | 0.93× | 0.44× | 2/10 | 0/10 |
| spread-sparse-NONE-group | 7.44 | 13.82 | 7.69 | 0.96× | 1.91× | 3/10 | 10/10 |
| URL-dense-SNAPPY-group | 131.96 | 81.18 | 144.78 | 0.98× | 0.56× | 5/10 | 1/10 |
| Title-dense-SNAPPY-group | 105.09 | 87.42 | 98.49 | 1.08× | 0.88× | 8/10 | 3/10 |
| models8 | 1.34 | 6.49 | 1.43 | 0.97× | 4.54× | 1/10 | 10/10 |
| top8 | 82.79 | 50.12 | 61.25 | 1.40× | 0.84× | 10/10 | 2/10 |
| phrases8 | 87.10 | 49.90 | 64.74 | 1.35× | 0.73× | 10/10 | 3/10 |
| rank-SearchPhrase-32 | 122.54 | 95.22 | 92.21 | 1.35× | 1.02× | 10/10 | 8/10 |
| Q13 phrase ranking | 499.27 | 437.78 | 357.72 | 1.46× | 1.21× | 10/10 | 8/10 |
| Q6 distinct phrases | 375.72 | 408.49 | 288.68 | 1.31× | 1.37× | 10/10 | 9/10 |
| exact-URL-8 | 206.73 | 141.56 | 155.92 | 1.25× | 0.94× | 10/10 | 3/10 |
| exact-Title-8 | 264.52 | 183.60 | 217.59 | 1.21× | 0.85× | 9/10 | 3/10 |
| exact-Referer-8 | 223.80 | 162.42 | 177.23 | 1.19× | 0.86× | 10/10 | 2/10 |
| Q37 URL ranking | 37.25 | 57.68 | 34.73 | 1.08× | 1.67× | 9/10 | 10/10 |
| Q38 Title ranking | 19.14 | 35.00 | 17.57 | 1.05× | 1.92× | 7/10 | 10/10 |

[strings-anchor](strings-anchor.csv)

