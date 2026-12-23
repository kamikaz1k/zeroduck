### list-index versus v42 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v42 | DuckDB | Candidate | vs v42 | vs DuckDB | Wins vs v42 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| members-models-100 | 6.62 | 71.96 | 6.80 | 0.98× | 11.49× | 0/6 | 6/6 |
| members-2-100 | 165.18 | 337.02 | 178.74 | 0.93× | 1.99× | 1/6 | 5/6 |
| members-8-100 | 131.48 | 345.17 | 133.62 | 0.97× | 2.51× | 2/6 | 6/6 |
| members-64-100 | 130.12 | 373.17 | 137.89 | 0.96× | 2.70× | 1/6 | 6/6 |
| members-512-100 | 196.34 | 337.83 | 132.84 | 1.48× | 2.49× | 6/6 | 6/6 |
| members-4096-100 | 5333.77 | 463.26 | 157.15 | 33.66× | 3.04× | 6/6 | 6/6 |

[list-large](list-large.csv)

