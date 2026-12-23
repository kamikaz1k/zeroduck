### work-steal versus v37 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v37 | DuckDB | Candidate | vs v37 | vs DuckDB | Wins vs v37 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| URL nonempty | 27.17 | 49.22 | 27.36 | 0.99× | 1.78× | 2/8 | 8/8 |
| Title nonempty | 64.12 | 83.10 | 47.10 | 1.40× | 1.71× | 8/8 | 8/8 |
| Model nonempty | 1.01 | 3.87 | 0.96 | 1.06× | 4.10× | 7/8 | 8/8 |
| NYC taxi | 14.10 | 33.79 | 11.68 | 1.25× | 2.94× | 8/8 | 8/8 |
| Hits regions | 4.06 | 8.55 | 3.94 | 1.03× | 2.14× | 7/8 | 8/8 |
| SF10 lineitem | 58.83 | 111.13 | 45.53 | 1.31× | 2.44× | 7/8 | 8/8 |
| users8 | 11.60 | 22.96 | 10.82 | 1.05× | 2.11× | 7/8 | 8/8 |
| phrases8 | 51.81 | 36.19 | 35.38 | 1.50× | 1.07× | 7/8 | 5/8 |
| top8 | 55.16 | 38.76 | 36.35 | 1.53× | 1.06× | 8/8 | 7/8 |
| Q37 URL ranking | 32.07 | 53.42 | 33.14 | 0.95× | 1.64× | 2/8 | 8/8 |
| Q38 Title ranking | 15.98 | 33.51 | 15.62 | 1.00× | 2.10× | 4/8 | 8/8 |
| urlraw8 | 27.67 | 78.08 | 27.71 | 1.01× | 2.78× | 6/8 | 8/8 |
| titleraw8 | 64.01 | 244.89 | 49.41 | 1.33× | 5.10× | 6/8 | 8/8 |
| exact-URL-8 | 154.01 | 139.24 | 138.08 | 1.12× | 1.00× | 5/8 | 4/8 |
| exact-Title-8 | 202.43 | 160.18 | 145.06 | 1.38× | 1.08× | 8/8 | 7/8 |
| exact-Referer-8 | 162.51 | 141.47 | 139.76 | 1.18× | 1.01× | 6/8 | 5/8 |

[steal-groups](steal-groups.csv)

