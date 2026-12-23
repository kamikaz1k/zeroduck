### list-index versus v42 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v42 | DuckDB | Candidate | vs v42 | vs DuckDB | Wins vs v42 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| members-models-8 | 1.16 | 8.25 | 1.17 | 1.04× | 6.87× | 6/9 | 9/9 |
| members-2-8 | 22.74 | 33.61 | 23.54 | 0.98× | 1.48× | 3/9 | 9/9 |
| members-8-8 | 18.16 | 39.50 | 18.78 | 0.97× | 2.04× | 0/9 | 9/9 |
| members-64-8 | 18.55 | 38.76 | 18.83 | 0.99× | 2.06× | 1/9 | 9/9 |
| members-512-8 | 34.13 | 48.54 | 21.38 | 1.53× | 2.41× | 9/9 | 9/9 |
| members-4096-8 | 645.23 | 82.38 | 21.66 | 29.90× | 3.52× | 9/9 | 9/9 |

[list-small](list-small.csv)

