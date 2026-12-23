### tier-4 versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-4-exact | 92.91 | 42.95 | 85.28 | 1.17× | 0.53× | 8/10 | 0/10 |
| large-8-exact | 254.81 | 94.00 | 268.75 | 1.00× | 0.33× | 5/10 | 1/10 |
| large-12-exact | 445.21 | 198.11 | 487.41 | 0.93× | 0.35× | 2/10 | 0/10 |
| large-17-exact | 876.38 | 273.74 | 941.31 | 0.97× | 0.30× | 3/10 | 0/10 |
| large-24-exact | 1444.14 | 406.54 | 1531.80 | 0.94× | 0.26× | 2/10 | 0/10 |
| large-27-exact | 2123.75 | 621.27 | 2574.14 | 0.87× | 0.23× | 4/10 | 0/10 |
| large-17-group | 839.50 | 412.67 | 936.58 | 0.90× | 0.32× | 0/10 | 1/10 |

[large46-a](large46-a.csv) · [large46-b](large46-b.csv)

