### tier-16 versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-4-exact | 97.77 | 43.16 | 84.85 | 1.21× | 0.50× | 4/5 | 0/5 |
| large-8-exact | 251.57 | 85.76 | 251.22 | 1.01× | 0.31× | 3/5 | 0/5 |
| large-12-exact | 447.88 | 151.56 | 546.97 | 0.82× | 0.25× | 2/5 | 0/5 |
| large-17-exact | 820.95 | 275.53 | 1245.18 | 0.59× | 0.18× | 0/5 | 0/5 |
| large-24-exact | 1441.79 | 404.48 | 2803.90 | 0.53× | 0.18× | 0/5 | 0/5 |
| large-27-exact | 2116.68 | 642.96 | 3499.74 | 0.64× | 0.18× | 0/5 | 0/5 |
| large-17-group | 814.78 | 395.88 | 1241.73 | 0.66× | 0.28× | 0/5 | 0/5 |

[large46-a](large46-a.csv)

