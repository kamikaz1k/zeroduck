### list-length versus v42 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v42 | DuckDB | Candidate | vs v42 | vs DuckDB | Wins vs v42 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| common-plain-first-2 | 7.63 | 4.34 | 2.57 | 2.96× | 1.73× | 8/8 | 8/8 |
| common-plain-last-4 | 2.53 | 5.50 | 2.58 | 0.97× | 2.04× | 0/8 | 7/8 |
| common-plain-first-64 | 3.35 | 5.55 | 3.04 | 1.33× | 2.17× | 5/8 | 8/8 |
| common-plain-last-64 | 3.77 | 5.37 | 2.45 | 1.56× | 2.13× | 8/8 | 8/8 |
| common-plain-dense-64 | 29.40 | 5.97 | 3.73 | 9.41× | 1.58× | 8/8 | 8/8 |
| common-plain-dense-256 | 418.59 | 8.58 | 4.78 | 92.65× | 1.85× | 8/8 | 8/8 |
| common-dict-first-2 | 1.28 | 2.84 | 1.16 | 1.14× | 2.38× | 5/8 | 8/8 |
| common-dict-last-4 | 0.97 | 2.79 | 1.02 | 0.98× | 2.71× | 1/8 | 8/8 |
| common-dict-first-64 | 1.00 | 3.33 | 1.08 | 0.95× | 3.10× | 1/8 | 8/8 |
| common-dict-last-64 | 1.08 | 3.54 | 1.16 | 0.93× | 2.93× | 0/8 | 8/8 |
| common-dict-dense-64 | 1.07 | 2.89 | 0.88 | 1.20× | 3.27× | 8/8 | 8/8 |
| common-dict-dense-256 | 4.00 | 4.23 | 1.02 | 3.97× | 4.14× | 8/8 | 8/8 |

[list-prefix](list-prefix.csv)

