### stats-range versus v38 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v38 | DuckDB | Candidate | vs v38 | vs DuckDB | Wins vs v38 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| URL nonempty | 28.88 | 54.27 | 11.09 | 2.60× | 4.92× | 6/6 | 6/6 |
| Title nonempty | 50.29 | 82.67 | 38.38 | 1.29× | 2.11× | 6/6 | 6/6 |
| Model nonempty | 0.98 | 4.28 | 0.99 | 1.04× | 4.31× | 4/6 | 6/6 |
| urlraw100 | 273.52 | 973.97 | 114.89 | 2.59× | 8.93× | 6/6 | 6/6 |
| titleraw100 | 429.45 | 2126.20 | 284.55 | 1.39× | 7.26× | 5/6 | 6/6 |

[stat-first](stat-first.csv)

