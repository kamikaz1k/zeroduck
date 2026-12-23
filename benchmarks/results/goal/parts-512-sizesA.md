### parts-512 versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 239.27 | 462.51 | 265.17 | 0.90× | 1.72× | 3/10 | 9/10 |
| report-Q11-100 | 65.51 | 134.04 | 60.40 | 0.97× | 2.31× | 4/10 | 10/10 |
| report-Q14-100 | 500.81 | 973.18 | 549.46 | 0.92× | 1.74× | 5/10 | 8/10 |
| report-Q9-8 | 28.84 | 35.29 | 36.05 | 0.88× | 1.10× | 1/10 | 8/10 |
| report-Q11-8 | 9.42 | 13.97 | 12.13 | 0.80× | 1.11× | 2/10 | 9/10 |
| report-Q14-8 | 51.81 | 83.12 | 50.25 | 0.98× | 1.53× | 4/10 | 10/10 |
| pairs-runs | 7.76 | 16.33 | 10.42 | 0.74× | 1.54× | 0/10 | 10/10 |
| pairs-shuffled | 21.02 | 30.86 | 35.98 | 0.64× | 0.99× | 1/10 | 5/10 |
| pairs-taxi | 206.48 | 102.34 | 172.30 | 1.00× | 0.59× | 5/10 | 0/10 |
| pairs-quantity | 599.70 | 631.72 | 770.63 | 0.80× | 0.82× | 2/10 | 4/10 |
| pairs-regions | 26.21 | 26.53 | 31.54 | 0.82× | 0.76× | 1/10 | 1/10 |
| pairs-engine | 21.17 | 37.46 | 25.37 | 0.84× | 1.47× | 0/10 | 10/10 |
| pairs-counter | 24.81 | 48.97 | 27.49 | 1.01× | 1.88× | 5/10 | 9/10 |
| pairs-refresh | 24.50 | 33.64 | 29.16 | 0.89× | 1.19× | 1/10 | 8/10 |
| distinct-wide | 12.21 | 18.63 | 17.30 | 0.72× | 1.19× | 2/10 | 7/10 |
| distinct-sparse | 5.82 | 6.55 | 8.45 | 0.72× | 0.79× | 3/10 | 0/10 |
| distinct-hot | 9.58 | 18.70 | 13.27 | 0.72× | 1.49× | 0/10 | 10/10 |
| users8 | 9.25 | 23.55 | 9.34 | 1.01× | 2.48× | 5/10 | 10/10 |

[parts47-a](parts47-a.csv)

