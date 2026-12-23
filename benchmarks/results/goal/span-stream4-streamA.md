### span-stream4 versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 222.40 | 504.06 | 245.66 | 0.93× | 1.97× | 3/12 | 12/12 |
| report-Q9-8 | 25.02 | 34.38 | 25.60 | 0.96× | 1.35× | 3/12 | 12/12 |
| report-Q11-8 | 10.23 | 14.86 | 9.83 | 1.05× | 1.45× | 8/12 | 11/12 |
| report-Q14-8 | 54.87 | 85.61 | 50.54 | 1.11× | 1.66× | 8/12 | 12/12 |
| pairs-shuffled | 22.60 | 31.84 | 25.41 | 0.97× | 1.34× | 4/12 | 10/12 |
| pairs-runs | 7.87 | 16.78 | 7.78 | 1.05× | 2.18× | 8/12 | 12/12 |
| pairs-refresh | 27.83 | 40.21 | 28.99 | 1.02× | 1.47× | 8/12 | 12/12 |
| pairs-quantity | 680.26 | 619.90 | 656.00 | 1.08× | 0.94× | 8/12 | 6/12 |
| pairs-engine | 26.76 | 45.09 | 33.92 | 0.86× | 1.51× | 4/12 | 11/12 |
| pairs-regions | 23.01 | 18.40 | 26.83 | 0.98× | 0.77× | 5/12 | 0/12 |
| pairs-taxi | 183.39 | 115.78 | 200.86 | 1.01× | 0.57× | 7/12 | 0/12 |
| pairs-counter | 15.53 | 31.83 | 17.45 | 0.98× | 1.93× | 5/12 | 12/12 |
| distinct-hot | 9.81 | 18.69 | 9.28 | 1.00× | 1.93× | 6/12 | 12/12 |
| distinct-sparse | 5.72 | 6.45 | 5.90 | 0.99× | 1.08× | 4/12 | 11/12 |
| distinct-wide | 10.29 | 18.10 | 10.93 | 1.04× | 1.89× | 6/12 | 11/12 |
| distinct-one | 23.99 | 29.16 | 25.61 | 0.92× | 1.15× | 4/12 | 9/12 |

[stream46-a](stream46-a.csv)

