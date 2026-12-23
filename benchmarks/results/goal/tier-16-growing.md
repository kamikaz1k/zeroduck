### tier-16 versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-4-exact | 92.91 | 42.95 | 85.22 | 1.07× | 0.50× | 7/10 | 0/10 |
| large-8-exact | 254.81 | 94.00 | 267.82 | 0.97× | 0.35× | 5/10 | 1/10 |
| large-12-exact | 445.21 | 198.11 | 546.48 | 0.82× | 0.37× | 2/10 | 0/10 |
| large-17-exact | 876.38 | 273.74 | 1342.36 | 0.60× | 0.19× | 0/10 | 0/10 |
| large-24-exact | 1444.14 | 406.54 | 2638.67 | 0.54× | 0.16× | 0/10 | 0/10 |
| large-27-exact | 2123.75 | 621.27 | 3782.64 | 0.61× | 0.17× | 1/10 | 0/10 |
| large-17-group | 839.50 | 412.67 | 1262.10 | 0.63× | 0.28× | 0/10 | 0/10 |

[large46-a](large46-a.csv) · [large46-b](large46-b.csv)

