### tier-4 versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-17-group | 857.26 | 476.20 | 878.57 | 0.97× | 0.33× | 0/5 | 1/5 |
| large-27-exact | 2130.82 | 511.01 | 2399.59 | 0.91× | 0.20× | 2/5 | 0/5 |
| large-24-exact | 1446.49 | 408.59 | 1479.88 | 0.98× | 0.28× | 1/5 | 0/5 |
| large-17-exact | 900.31 | 247.70 | 987.67 | 0.98× | 0.31× | 2/5 | 0/5 |
| large-12-exact | 442.77 | 259.35 | 489.86 | 0.93× | 0.39× | 0/5 | 0/5 |
| large-8-exact | 258.04 | 94.09 | 261.23 | 1.08× | 0.37× | 3/5 | 1/5 |
| large-4-exact | 87.93 | 42.74 | 86.34 | 1.14× | 0.55× | 4/5 | 0/5 |

[large46-b](large46-b.csv)

