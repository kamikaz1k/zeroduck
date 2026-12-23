### tier-16 versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-17-group | 857.26 | 476.20 | 1500.48 | 0.56× | 0.28× | 0/5 | 0/5 |
| large-27-exact | 2130.82 | 511.01 | 4579.73 | 0.58× | 0.12× | 1/5 | 0/5 |
| large-24-exact | 1446.49 | 408.59 | 2611.35 | 0.54× | 0.14× | 0/5 | 0/5 |
| large-17-exact | 900.31 | 247.70 | 1381.90 | 0.61× | 0.19× | 0/5 | 0/5 |
| large-12-exact | 442.77 | 259.35 | 536.62 | 0.83× | 0.47× | 0/5 | 0/5 |
| large-8-exact | 258.04 | 94.09 | 273.22 | 0.93× | 0.36× | 2/5 | 1/5 |
| large-4-exact | 87.93 | 42.74 | 90.18 | 1.02× | 0.49× | 3/5 | 0/5 |

[large46-b](large46-b.csv)

