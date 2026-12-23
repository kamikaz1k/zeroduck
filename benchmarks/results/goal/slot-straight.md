### slot-straight versus v40 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v40 | DuckDB | Candidate | vs v40 | vs DuckDB | Wins vs v40 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q37 URL ranking | 30.19 | 61.96 | 43.73 | 0.66× | 1.31× | 0/8 | 7/8 |
| Q38 Title ranking | 13.48 | 33.37 | 22.46 | 0.61× | 1.49× | 0/8 | 8/8 |
| phrases8 | 32.59 | 37.90 | 43.71 | 0.75× | 0.89× | 1/8 | 1/8 |
| top8 | 35.54 | 42.90 | 48.13 | 0.74× | 0.89× | 1/8 | 1/8 |
| self-many-exact | 51.85 | 47.98 | 35.30 | 1.53× | 1.35× | 7/8 | 6/8 |
| self-many-group | 64.55 | 44.55 | 47.48 | 1.38× | 0.92× | 8/8 | 2/8 |
| self-spread-group | 13.95 | 19.08 | 14.12 | 1.00× | 1.37× | 4/8 | 8/8 |
| exact-URL-8 | 133.85 | 148.31 | 125.42 | 1.12× | 1.15× | 6/8 | 6/8 |
| exact-Title-8 | 143.07 | 170.64 | 163.45 | 0.95× | 1.14× | 2/8 | 5/8 |
| exact-Referer-8 | 140.51 | 155.14 | 138.84 | 1.02× | 1.07× | 5/8 | 5/8 |
| many-dense-SNAPPY-group | 87.17 | 48.51 | 72.60 | 1.20× | 0.65× | 8/8 | 0/8 |
| many-sparse-SNAPPY-group | 22.63 | 17.27 | 21.56 | 1.03× | 0.80× | 7/8 | 0/8 |
| URL-dense-SNAPPY-group | 114.67 | 97.38 | 148.82 | 0.75× | 0.66× | 1/8 | 1/8 |
| URL-sparse-SNAPPY-group | 36.47 | 47.86 | 65.87 | 0.64× | 0.91× | 0/8 | 2/8 |
| rank-SearchPhrase-32 | 105.19 | 99.50 | 105.50 | 1.06× | 1.06× | 4/8 | 5/8 |
| Q6 distinct phrases | 357.14 | 427.55 | 300.07 | 1.20× | 1.42× | 6/8 | 6/8 |
| Q13 phrase ranking | 337.13 | 467.50 | 313.89 | 1.04× | 1.44× | 7/8 | 8/8 |

[slot-scale](slot-scale.csv)

