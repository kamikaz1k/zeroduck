### tier-4 versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-4-exact | 97.77 | 43.16 | 84.22 | 1.30× | 0.52× | 4/5 | 0/5 |
| large-8-exact | 251.57 | 85.76 | 276.26 | 0.91× | 0.32× | 2/5 | 0/5 |
| large-12-exact | 447.88 | 151.56 | 484.97 | 0.98× | 0.30× | 2/5 | 0/5 |
| large-17-exact | 820.95 | 275.53 | 906.13 | 0.96× | 0.30× | 1/5 | 0/5 |
| large-24-exact | 1441.79 | 404.48 | 1539.44 | 0.94× | 0.25× | 1/5 | 0/5 |
| large-27-exact | 2116.68 | 642.96 | 2816.83 | 0.77× | 0.32× | 2/5 | 0/5 |
| large-17-group | 814.78 | 395.88 | 959.85 | 0.85× | 0.32× | 0/5 | 0/5 |

[large46-a](large46-a.csv)

