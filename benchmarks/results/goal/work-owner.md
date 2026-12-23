### work-first versus v37 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v37 | DuckDB | Candidate | vs v37 | vs DuckDB | Wins vs v37 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q37 URL ranking | 32.12 | 53.47 | 32.74 | 0.99× | 1.58× | 3/8 | 8/8 |
| Q38 Title ranking | 17.62 | 33.65 | 16.97 | 1.03× | 2.03× | 5/8 | 8/8 |
| SF10 lineitem | 59.00 | 113.37 | 48.77 | 1.29× | 2.41× | 7/8 | 8/8 |
| NYC taxi | 12.58 | 29.48 | 10.22 | 1.22× | 2.77× | 7/8 | 8/8 |
| URL nonempty | 30.22 | 49.39 | 27.67 | 1.05× | 1.74× | 5/8 | 7/8 |
| Title nonempty | 63.29 | 73.71 | 45.23 | 1.40× | 1.63× | 8/8 | 8/8 |
| Model nonempty | 1.01 | 3.76 | 0.89 | 1.14× | 4.17× | 7/8 | 8/8 |
| phrases8 | 52.05 | 38.08 | 33.32 | 1.55× | 1.14× | 8/8 | 7/8 |
| top8 | 55.64 | 38.83 | 36.04 | 1.53× | 1.06× | 8/8 | 8/8 |
| Q5 distinct users | 101.22 | 279.72 | 101.85 | 1.00× | 2.76× | 5/8 | 8/8 |
| Q6 distinct phrases | 287.04 | 366.43 | 288.43 | 0.99× | 1.30× | 3/8 | 8/8 |
| Q13 phrase ranking | 311.27 | 380.92 | 313.82 | 1.00× | 1.16× | 4/8 | 7/8 |
| Q21 URL contains | 411.97 | 1240.46 | 423.19 | 0.98× | 2.95× | 3/8 | 8/8 |

[work-owner](work-owner.csv)

