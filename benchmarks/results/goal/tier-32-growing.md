### tier-32 versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-4-exact | 92.91 | 42.95 | 77.29 | 1.17× | 0.54× | 9/10 | 0/10 |
| large-8-exact | 254.81 | 94.00 | 276.85 | 0.95× | 0.34× | 3/10 | 0/10 |
| large-12-exact | 445.21 | 198.11 | 640.24 | 0.71× | 0.32× | 2/10 | 0/10 |
| large-17-exact | 876.38 | 273.74 | 1796.45 | 0.44× | 0.14× | 0/10 | 0/10 |
| large-24-exact | 1444.14 | 406.54 | 3733.27 | 0.40× | 0.11× | 0/10 | 0/10 |
| large-27-exact | 2123.75 | 621.27 | 4603.60 | 0.47× | 0.12× | 0/10 | 0/10 |
| large-17-group | 839.50 | 412.67 | 1981.48 | 0.42× | 0.20× | 0/10 | 0/10 |

[large46-a](large46-a.csv) · [large46-b](large46-b.csv)

