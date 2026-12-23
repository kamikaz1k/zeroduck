### slot-tiny versus v39 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v39 | DuckDB | Candidate | vs v39 | vs DuckDB | Wins vs v39 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q37 URL ranking | 38.32 | 57.31 | 30.42 | 1.24× | 1.82× | 8/8 | 8/8 |
| Q38 Title ranking | 20.63 | 40.68 | 14.80 | 1.38× | 2.59× | 7/8 | 8/8 |
| spread-sparse-NONE-group | 8.61 | 17.19 | 7.57 | 0.98× | 2.07× | 3/8 | 8/8 |
| many-dense-NONE-group | 105.21 | 52.62 | 162.86 | 0.63× | 0.31× | 0/8 | 0/8 |
| URL-dense-SNAPPY-group | 123.64 | 80.98 | 160.42 | 0.78× | 0.50× | 0/8 | 0/8 |
| Title-dense-SNAPPY-group | 119.05 | 90.26 | 126.64 | 0.80× | 0.69× | 2/8 | 0/8 |
| self-spread-group | 15.98 | 25.21 | 16.45 | 1.00× | 1.41× | 4/8 | 7/8 |
| self-many-group | 70.60 | 44.40 | 140.25 | 0.52× | 0.34× | 0/8 | 0/8 |
| models8 | 1.99 | 8.30 | 1.55 | 1.15× | 5.19× | 6/8 | 8/8 |
| phrases8 | 33.03 | 38.46 | 43.82 | 0.77× | 0.85× | 1/8 | 0/8 |
| top8 | 37.56 | 45.11 | 48.88 | 0.76× | 0.89× | 0/8 | 2/8 |
| rank-SearchPhrase-32 | 93.02 | 103.53 | 109.68 | 0.89× | 1.07× | 3/8 | 5/8 |
| Q13 phrase ranking | 336.14 | 476.59 | 440.00 | 0.75× | 1.02× | 0/8 | 5/8 |
| Q6 distinct phrases | 302.17 | 433.89 | 398.04 | 0.77× | 1.07× | 1/8 | 6/8 |
| exact-Title-8 | 142.98 | 211.31 | 165.50 | 0.88× | 1.10× | 2/8 | 6/8 |

[slot-first](slot-first.csv)

