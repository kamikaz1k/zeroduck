### list-length versus list-index and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | list-index | DuckDB | Candidate | vs list-index | vs DuckDB | Wins vs list-index | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| members-4096-100 | 154.26 | 443.81 | 123.42 | 1.23× | 3.52× | 8/9 | 9/9 |
| members-512-100 | 138.10 | 354.35 | 110.94 | 1.20× | 3.14× | 7/9 | 9/9 |
| members-64-100 | 131.05 | 321.86 | 108.47 | 1.21× | 2.97× | 9/9 | 9/9 |
| members-8-100 | 139.97 | 335.59 | 107.27 | 1.25× | 3.07× | 9/9 | 9/9 |
| members-2-100 | 173.89 | 340.08 | 114.64 | 1.65× | 2.76× | 9/9 | 9/9 |
| members-models-100 | 6.03 | 63.96 | 6.16 | 1.02× | 10.35× | 6/9 | 9/9 |

[list-full](list-full.csv)

