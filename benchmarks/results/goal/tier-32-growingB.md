### tier-32 versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-17-group | 857.26 | 476.20 | 1886.87 | 0.44× | 0.26× | 0/5 | 0/5 |
| large-27-exact | 2130.82 | 511.01 | 4905.64 | 0.47× | 0.10× | 0/5 | 0/5 |
| large-24-exact | 1446.49 | 408.59 | 3715.35 | 0.40× | 0.11× | 0/5 | 0/5 |
| large-17-exact | 900.31 | 247.70 | 1796.49 | 0.49× | 0.13× | 0/5 | 0/5 |
| large-12-exact | 442.77 | 259.35 | 645.59 | 0.65× | 0.40× | 0/5 | 0/5 |
| large-8-exact | 258.04 | 94.09 | 244.45 | 0.98× | 0.38× | 2/5 | 0/5 |
| large-4-exact | 87.93 | 42.74 | 77.03 | 1.16× | 0.56× | 4/5 | 0/5 |

[large46-b](large46-b.csv)

