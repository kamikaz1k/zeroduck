### list-length versus v42 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v42 | DuckDB | Candidate | vs v42 | vs DuckDB | Wins vs v42 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| members-models-8 | 1.34 | 8.59 | 1.33 | 1.01× | 6.93× | 4/8 | 8/8 |
| members-2-8 | 22.28 | 34.07 | 14.17 | 1.56× | 2.36× | 8/8 | 8/8 |
| members-8-8 | 18.22 | 38.61 | 14.42 | 1.26× | 2.69× | 8/8 | 8/8 |
| members-64-8 | 18.79 | 41.56 | 16.07 | 1.15× | 2.50× | 6/8 | 8/8 |
| members-512-8 | 26.50 | 42.65 | 15.42 | 1.72× | 2.75× | 8/8 | 8/8 |
| members-4096-8 | 606.68 | 76.61 | 19.65 | 35.24× | 3.81× | 8/8 | 8/8 |
| members-models-100 | 5.84 | 62.57 | 6.05 | 0.99× | 10.36× | 2/8 | 8/8 |
| members-2-100 | 173.46 | 313.33 | 105.47 | 1.60× | 2.90× | 8/8 | 8/8 |
| members-8-100 | 130.46 | 324.46 | 107.69 | 1.20× | 2.96× | 6/8 | 8/8 |
| members-64-100 | 152.49 | 377.21 | 114.92 | 1.17× | 3.23× | 7/8 | 8/8 |
| members-512-100 | 195.40 | 352.22 | 112.06 | 1.76× | 3.04× | 8/8 | 8/8 |

[list-mask](list-mask.csv)

