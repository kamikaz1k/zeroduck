### slot-wide versus v40 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v40 | DuckDB | Candidate | vs v40 | vs DuckDB | Wins vs v40 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q37 URL ranking | 30.19 | 61.96 | 38.34 | 0.76× | 1.58× | 1/8 | 6/8 |
| Q38 Title ranking | 13.48 | 33.37 | 16.18 | 0.83× | 2.07× | 0/8 | 8/8 |
| phrases8 | 32.59 | 37.90 | 34.87 | 0.95× | 1.11× | 2/8 | 8/8 |
| top8 | 35.54 | 42.90 | 39.10 | 0.92× | 1.10× | 1/8 | 8/8 |
| self-many-exact | 51.85 | 47.98 | 39.71 | 1.43× | 1.26× | 7/8 | 5/8 |
| self-many-group | 64.55 | 44.55 | 48.46 | 1.34× | 0.89× | 8/8 | 2/8 |
| self-spread-group | 13.95 | 19.08 | 14.10 | 0.98× | 1.35× | 2/8 | 7/8 |
| exact-URL-8 | 133.85 | 148.31 | 142.85 | 0.95× | 1.02× | 4/8 | 4/8 |
| exact-Title-8 | 143.07 | 170.64 | 143.04 | 1.00× | 1.20× | 4/8 | 7/8 |
| exact-Referer-8 | 140.51 | 155.14 | 140.13 | 1.06× | 1.16× | 4/8 | 6/8 |
| many-dense-SNAPPY-group | 87.17 | 48.51 | 74.40 | 1.24× | 0.67× | 7/8 | 0/8 |
| many-sparse-SNAPPY-group | 22.63 | 17.27 | 21.47 | 1.04× | 0.80× | 7/8 | 0/8 |
| URL-dense-SNAPPY-group | 114.67 | 97.38 | 143.98 | 0.82× | 0.75× | 3/8 | 0/8 |
| URL-sparse-SNAPPY-group | 36.47 | 47.86 | 48.87 | 0.71× | 0.98× | 2/8 | 4/8 |
| rank-SearchPhrase-32 | 105.19 | 99.50 | 88.51 | 1.14× | 1.13× | 6/8 | 6/8 |
| Q6 distinct phrases | 357.14 | 427.55 | 285.74 | 1.13× | 1.44× | 6/8 | 8/8 |
| Q13 phrase ranking | 337.13 | 467.50 | 418.51 | 0.88× | 1.21× | 3/8 | 6/8 |

[slot-scale](slot-scale.csv)

