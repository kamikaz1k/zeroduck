### measure-skip versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 467.13 | 576.13 | 451.19 | 1.07× | 1.27× | 5/8 | 7/8 |
| report-Q11-100 | 61.84 | 111.37 | 62.56 | 1.00× | 1.80× | 5/8 | 8/8 |
| report-Q15-8 | 55.43 | 59.11 | 55.69 | 1.00× | 1.04× | 4/8 | 5/8 |
| report-Q11-8 | 10.45 | 12.37 | 9.89 | 1.05× | 1.26× | 6/8 | 8/8 |
| report-Q14-8 | 51.28 | 72.38 | 51.65 | 0.99× | 1.40× | 3/8 | 8/8 |
| composite-hot | 6.73 | 8.67 | 7.07 | 0.94× | 1.24× | 2/8 | 7/8 |
| composite-one | 20.29 | 17.03 | 20.16 | 1.01× | 0.85× | 4/8 | 0/8 |
| composite-wide | 29.87 | 18.03 | 28.66 | 1.06× | 0.60× | 6/8 | 0/8 |
| composite-sparse | 5.79 | 5.52 | 5.96 | 0.97× | 0.94× | 2/8 | 2/8 |
| distinct-one | 23.03 | 27.33 | 22.72 | 1.01× | 1.20× | 5/8 | 7/8 |
| distinct-hot | 9.49 | 20.76 | 9.60 | 0.94× | 1.95× | 3/8 | 8/8 |
| distinct-wide | 14.71 | 18.35 | 12.46 | 1.16× | 1.47× | 5/8 | 8/8 |
| distinct-sparse | 6.21 | 5.94 | 6.39 | 0.96× | 0.93× | 3/8 | 2/8 |
| Q37 URL ranking | 28.32 | 61.78 | 26.67 | 1.01× | 2.18× | 7/8 | 8/8 |
| Q38 Title ranking | 15.60 | 41.98 | 15.25 | 1.04× | 2.77× | 5/8 | 8/8 |
| SF10 lineitem | 41.69 | 119.25 | 44.19 | 0.98× | 2.74× | 2/8 | 8/8 |
| NYC taxi | 10.23 | 31.13 | 10.40 | 1.00× | 2.99× | 4/8 | 8/8 |
| report-Q14-100 | 466.49 | 770.59 | 444.88 | 1.01× | 1.70× | 4/8 | 8/8 |

[measure46](measure46.csv)

