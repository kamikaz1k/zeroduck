### work-small versus v37 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v37 | DuckDB | Candidate | vs v37 | vs DuckDB | Wins vs v37 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| subset-2-lineitem | 29.80 | 23.09 | 9.18 | 3.24× | 2.46× | 8/8 | 8/8 |
| subset-4-lineitem | 29.78 | 39.09 | 16.43 | 1.81× | 2.46× | 8/8 | 8/8 |
| subset-6-lineitem | 30.00 | 57.60 | 23.03 | 1.30× | 2.47× | 8/8 | 8/8 |
| subset-2-taxi | 5.82 | 5.98 | 2.33 | 2.48× | 2.56× | 8/8 | 8/8 |
| subset-4-taxi | 6.84 | 10.41 | 4.00 | 1.71× | 2.60× | 8/8 | 8/8 |
| subset-6-taxi | 7.39 | 16.65 | 6.27 | 1.18× | 2.64× | 6/8 | 8/8 |
| subset-4-users8 | 10.86 | 18.06 | 10.48 | 1.04× | 1.78× | 7/8 | 8/8 |
| subset-2-URL | 26.44 | 28.94 | 14.02 | 1.88× | 2.07× | 8/8 | 8/8 |
| subset-4-URL | 26.74 | 30.60 | 17.20 | 1.56× | 1.73× | 8/8 | 8/8 |
| subset-4-Title | 62.41 | 40.89 | 22.99 | 2.70× | 1.73× | 8/8 | 8/8 |
| subset-4-MobilePhoneModel | 1.00 | 2.96 | 0.96 | 1.04× | 3.09× | 5/8 | 8/8 |
| subset-4-phrases8 | 47.49 | 26.80 | 22.45 | 2.10× | 1.20× | 8/8 | 8/8 |
| subset-4-top8 | 53.09 | 31.21 | 25.59 | 1.98× | 1.09× | 7/8 | 5/8 |

[work-prefix](work-prefix.csv)

