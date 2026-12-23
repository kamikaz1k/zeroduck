### tier-32 versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-4-exact | 97.77 | 43.16 | 77.55 | 1.30× | 0.53× | 5/5 | 0/5 |
| large-8-exact | 251.57 | 85.76 | 295.67 | 0.93× | 0.31× | 1/5 | 0/5 |
| large-12-exact | 447.88 | 151.56 | 617.49 | 0.74× | 0.22× | 2/5 | 0/5 |
| large-17-exact | 820.95 | 275.53 | 1750.38 | 0.42× | 0.15× | 0/5 | 0/5 |
| large-24-exact | 1441.79 | 404.48 | 3743.27 | 0.39× | 0.11× | 0/5 | 0/5 |
| large-27-exact | 2116.68 | 642.96 | 4564.92 | 0.46× | 0.14× | 0/5 | 0/5 |
| large-17-group | 814.78 | 395.88 | 2090.65 | 0.42× | 0.17× | 0/5 | 0/5 |

[large46-a](large46-a.csv)

