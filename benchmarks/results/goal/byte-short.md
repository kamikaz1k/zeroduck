### byte-short versus byte-prefetch and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | byte-prefetch | DuckDB | Candidate | vs byte-prefetch | vs DuckDB | Wins vs byte-prefetch | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| self-hot-group | 14.94 | 19.25 | 13.18 | 1.14× | 1.47× | 8/8 | 8/8 |
| self-spread-group | 14.17 | 18.33 | 12.54 | 1.14× | 1.46× | 8/8 | 8/8 |
| self-spread-exact | 9.87 | 17.42 | 8.32 | 1.19× | 2.08× | 6/8 | 8/8 |
| self-many-group | 58.30 | 38.28 | 52.16 | 1.13× | 0.73× | 8/8 | 0/8 |
| self-many-exact | 50.15 | 36.47 | 44.24 | 1.14× | 0.85× | 8/8 | 0/8 |
| self-dict-group | 4.58 | 6.73 | 4.59 | 0.98× | 1.45× | 4/8 | 8/8 |
| many-dense-NONE-group | 94.90 | 42.51 | 89.29 | 1.11× | 0.52× | 6/8 | 0/8 |
| spread-sparse-NONE-group | 6.13 | 13.05 | 5.96 | 1.02× | 2.15× | 5/8 | 8/8 |
| exact-URL-8 | 124.85 | 136.86 | 123.63 | 1.02× | 1.11× | 6/8 | 8/8 |
| exact-Title-8 | 178.56 | 161.73 | 177.88 | 1.00× | 0.87× | 5/8 | 1/8 |
| top8 | 53.19 | 39.38 | 52.86 | 1.00× | 0.74× | 4/8 | 1/8 |
| phrases8 | 48.52 | 36.49 | 48.33 | 1.00× | 0.74× | 4/8 | 1/8 |
| Q6 distinct phrases | 285.32 | 397.64 | 298.52 | 0.91× | 1.33× | 3/8 | 5/8 |
| Q13 phrase ranking | 340.09 | 423.69 | 332.90 | 0.98× | 1.22× | 4/8 | 7/8 |

[byte-small](byte-small.csv)

