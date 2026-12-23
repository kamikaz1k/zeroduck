### dict-direct versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 467.13 | 576.13 | 440.80 | 1.09× | 1.27× | 5/8 | 8/8 |
| report-Q11-100 | 61.84 | 111.37 | 53.71 | 1.16× | 2.05× | 8/8 | 8/8 |
| report-Q15-8 | 55.43 | 59.11 | 55.75 | 1.00× | 1.03× | 4/8 | 6/8 |
| report-Q11-8 | 10.45 | 12.37 | 8.82 | 1.21× | 1.43× | 7/8 | 8/8 |
| report-Q14-8 | 51.28 | 72.38 | 50.74 | 1.01× | 1.43× | 8/8 | 8/8 |
| composite-hot | 6.73 | 8.67 | 6.69 | 0.99× | 1.36× | 4/8 | 8/8 |
| composite-one | 20.29 | 17.03 | 20.03 | 1.02× | 0.85× | 6/8 | 1/8 |
| composite-wide | 29.87 | 18.03 | 29.13 | 1.06× | 0.61× | 6/8 | 0/8 |
| composite-sparse | 5.79 | 5.52 | 5.80 | 0.98× | 0.91× | 3/8 | 2/8 |
| distinct-one | 23.03 | 27.33 | 22.74 | 0.99× | 1.20× | 3/8 | 7/8 |
| distinct-hot | 9.49 | 20.76 | 9.67 | 0.97× | 2.12× | 4/8 | 8/8 |
| distinct-wide | 14.71 | 18.35 | 14.14 | 0.99× | 1.43× | 3/8 | 8/8 |
| distinct-sparse | 6.21 | 5.94 | 6.46 | 0.96× | 0.92× | 0/8 | 2/8 |
| Q37 URL ranking | 28.32 | 61.78 | 26.32 | 1.03× | 2.15× | 5/8 | 8/8 |
| Q38 Title ranking | 15.60 | 41.98 | 15.75 | 0.96× | 2.53× | 2/8 | 8/8 |
| SF10 lineitem | 41.69 | 119.25 | 44.24 | 0.99× | 2.75× | 3/8 | 8/8 |
| NYC taxi | 10.23 | 31.13 | 10.41 | 0.99× | 2.93× | 4/8 | 8/8 |
| report-Q14-100 | 466.49 | 770.59 | 460.69 | 1.04× | 1.78× | 5/8 | 8/8 |

[measure46](measure46.csv)

