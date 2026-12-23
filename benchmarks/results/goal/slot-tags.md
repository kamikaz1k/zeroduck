### slot-run-tag versus v40 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v40 | DuckDB | Candidate | vs v40 | vs DuckDB | Wins vs v40 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q37 URL ranking | 27.95 | 56.87 | 28.73 | 0.95× | 1.96× | 2/8 | 8/8 |
| Q38 Title ranking | 12.77 | 34.54 | 13.30 | 0.95× | 2.47× | 0/8 | 8/8 |
| phrases8 | 38.53 | 43.99 | 37.17 | 1.00× | 1.18× | 4/8 | 5/8 |
| top8 | 37.33 | 40.80 | 37.83 | 1.01× | 1.05× | 4/8 | 5/8 |
| self-many-exact | 50.98 | 46.88 | 45.96 | 1.12× | 1.00× | 6/8 | 4/8 |
| self-many-group | 63.32 | 41.58 | 56.06 | 1.09× | 0.74× | 5/8 | 0/8 |
| self-spread-group | 14.66 | 20.67 | 14.62 | 1.03× | 1.38× | 4/8 | 8/8 |
| exact-URL-8 | 160.89 | 158.69 | 160.14 | 0.91× | 0.96× | 3/8 | 4/8 |
| exact-Title-8 | 171.40 | 198.32 | 145.27 | 1.03× | 1.23× | 4/8 | 6/8 |
| exact-Referer-8 | 133.98 | 158.55 | 138.30 | 0.96× | 1.16× | 3/8 | 8/8 |
| many-dense-SNAPPY-group | 98.01 | 46.71 | 86.29 | 1.15× | 0.56× | 6/8 | 1/8 |
| many-sparse-SNAPPY-group | 21.98 | 18.57 | 21.61 | 1.02× | 0.86× | 6/8 | 1/8 |
| URL-dense-SNAPPY-group | 101.64 | 85.44 | 97.87 | 1.01× | 0.89× | 5/8 | 2/8 |
| URL-sparse-SNAPPY-group | 31.66 | 44.50 | 34.15 | 0.98× | 1.16× | 2/8 | 6/8 |
| rank-SearchPhrase-32 | 92.18 | 124.88 | 88.30 | 1.04× | 1.37× | 5/8 | 7/8 |
| Q6 distinct phrases | 319.16 | 464.58 | 398.79 | 0.94× | 1.27× | 2/8 | 5/8 |
| Q13 phrase ranking | 362.82 | 513.28 | 351.33 | 0.98× | 1.24× | 4/8 | 7/8 |

[slot-run](slot-run.csv)

