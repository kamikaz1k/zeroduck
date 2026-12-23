### prefetch-overflow versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-8 | 54.74 | 64.06 | 65.00 | 0.84× | 1.00× | 1/6 | 3/6 |
| report-Q14-8 | 53.18 | 79.10 | 52.50 | 0.96× | 1.41× | 2/6 | 6/6 |
| report-Q11-100 | 63.29 | 116.16 | 61.60 | 1.00× | 1.84× | 3/6 | 6/6 |
| top8 | 34.53 | 38.90 | 34.65 | 1.00× | 1.12× | 4/6 | 6/6 |
| phrases8 | 30.70 | 34.86 | 30.72 | 1.00× | 1.13× | 3/6 | 6/6 |
| exact-Referer-8 | 185.27 | 160.10 | 130.92 | 1.25× | 1.11× | 4/6 | 4/6 |
| exact-Title-8 | 134.95 | 162.06 | 138.05 | 1.00× | 1.19× | 3/6 | 6/6 |
| exact-URL-8 | 121.08 | 143.72 | 125.21 | 0.98× | 1.10× | 2/6 | 5/6 |
| self-spread-group | 13.01 | 19.15 | 13.12 | 0.96× | 1.42× | 2/6 | 6/6 |
| self-many-group | 52.43 | 52.74 | 53.01 | 1.01× | 0.96× | 3/6 | 2/6 |
| self-many-exact | 32.18 | 34.91 | 31.21 | 0.96× | 1.10× | 2/6 | 5/6 |
| self-hot-group | 14.02 | 19.72 | 14.83 | 0.92× | 1.28× | 1/6 | 6/6 |
| self-dict-group | 3.50 | 5.69 | 3.58 | 0.99× | 1.62× | 2/6 | 6/6 |
| self-dict-exact | 2.09 | 4.73 | 2.05 | 1.05× | 2.28× | 4/6 | 6/6 |
| distinct-hot | 9.52 | 18.00 | 9.28 | 1.00× | 1.88× | 3/6 | 6/6 |
| distinct-one | 25.74 | 27.68 | 25.02 | 1.07× | 1.13× | 4/6 | 5/6 |
| composite-hot | 5.62 | 7.48 | 5.84 | 0.98× | 1.29× | 2/6 | 6/6 |
| composite-sparse | 6.43 | 5.86 | 6.21 | 1.05× | 0.97× | 4/6 | 2/6 |
| composite-wide | 28.90 | 18.16 | 28.21 | 1.00× | 0.64× | 3/6 | 1/6 |
| composite-one | 20.01 | 18.01 | 20.57 | 0.97× | 0.87× | 2/6 | 0/6 |
| report-Q15-100 | 451.25 | 581.59 | 436.55 | 0.97× | 1.34× | 3/6 | 6/6 |
| report-Q14-100 | 453.85 | 938.62 | 491.27 | 0.93× | 1.76× | 1/6 | 6/6 |
| Q13 phrase ranking | 284.41 | 452.58 | 294.91 | 0.98× | 1.59× | 3/6 | 5/6 |
| Q6 distinct phrases | 256.61 | 386.94 | 250.75 | 1.02× | 1.48× | 4/6 | 5/6 |

[key-hints46](key-hints46.csv)

