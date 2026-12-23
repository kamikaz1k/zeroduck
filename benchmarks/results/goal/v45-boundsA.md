### v45 versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| URL nonempty | 25.20 | 59.59 | 10.63 | 2.08× | 4.88× | 12/12 | 11/12 |
| Title nonempty | 49.20 | 84.55 | 40.49 | 1.24× | 2.11× | 11/12 | 12/12 |
| Model nonempty | 0.84 | 4.10 | 0.89 | 1.01× | 4.78× | 7/12 | 12/12 |
| find-title | 55.54 | 279.25 | 58.62 | 0.97× | 4.69× | 4/12 | 12/12 |
| find-url | 33.31 | 116.48 | 39.81 | 0.86× | 2.83× | 1/12 | 12/12 |
| Q37 URL ranking | 24.55 | 56.28 | 25.06 | 0.98× | 2.22× | 5/12 | 12/12 |
| Q38 Title ranking | 12.28 | 33.37 | 12.40 | 1.02× | 2.78× | 9/12 | 12/12 |
| Q2 count | 3.62 | 27.79 | 3.66 | 0.97× | 7.81× | 5/12 | 12/12 |
| Hits regions | 3.91 | 8.47 | 3.93 | 0.99× | 2.15× | 4/12 | 12/12 |
| NYC taxi | 9.89 | 28.33 | 9.98 | 1.00× | 2.81× | 5/12 | 12/12 |
| report-Q9-8 | 23.35 | 32.86 | 25.83 | 0.90× | 1.25× | 1/12 | 12/12 |
| report-Q11-8 | 10.42 | 15.32 | 10.75 | 0.95× | 1.43× | 6/12 | 12/12 |
| report-Q14-8 | 49.88 | 92.47 | 59.90 | 0.88× | 1.44× | 2/12 | 12/12 |
| report-Q15-8 | 49.40 | 58.19 | 53.39 | 0.91× | 1.10× | 2/12 | 11/12 |
| users8 | 9.04 | 23.84 | 9.86 | 0.99× | 2.52× | 6/12 | 12/12 |
| phrases8 | 29.33 | 43.20 | 34.05 | 0.84× | 1.25× | 2/12 | 9/12 |
| top8 | 32.81 | 41.53 | 40.50 | 0.78× | 1.04× | 2/12 | 6/12 |

[page47-a](page47-a.csv)

