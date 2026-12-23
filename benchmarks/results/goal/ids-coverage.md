### ids-covered versus v36 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v36 | DuckDB | Candidate | vs v36 | vs DuckDB | Wins vs v36 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| distinct-quantity | 22.50 | 13.21 | 4.96 | 4.52× | 2.66× | 8/8 | 8/8 |
| distinct-discount | 24.41 | 11.89 | 3.43 | 7.12× | 3.39× | 8/8 | 8/8 |
| distinct-pickup | 15.32 | 14.30 | 9.62 | 1.54× | 1.54× | 8/8 | 8/8 |
| distinct-model | 1.25 | 4.98 | 1.28 | 0.92× | 3.87× | 3/8 | 8/8 |
| distinct-width | 4.93 | 5.61 | 5.09 | 0.99× | 1.15× | 4/8 | 8/8 |
| distinct-day | 2.62 | 31.50 | 2.79 | 0.98× | 11.29× | 4/8 | 8/8 |
| distinct-region | 28.31 | 59.32 | 31.32 | 0.99× | 2.17× | 3/8 | 8/8 |
| distinct-counter | 6.02 | 32.97 | 6.08 | 0.96× | 5.40× | 3/8 | 8/8 |
| users8 | 29.01 | 23.72 | 28.88 | 1.00× | 0.82× | 3/8 | 1/8 |
| phrases8 | 53.73 | 37.66 | 67.19 | 0.81× | 0.58× | 2/8 | 0/8 |
| Q5 distinct users | 187.14 | 294.34 | 190.89 | 1.00× | 1.53× | 3/8 | 7/8 |

[ids-coverage](ids-coverage.csv)

