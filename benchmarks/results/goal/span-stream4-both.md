### span-stream4 versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 225.87 | 482.82 | 241.26 | 0.94× | 1.93× | 9/24 | 24/24 |
| report-Q9-8 | 25.69 | 33.37 | 25.78 | 0.98× | 1.27× | 10/24 | 24/24 |
| report-Q11-8 | 10.05 | 13.97 | 10.48 | 0.99× | 1.41× | 12/24 | 23/24 |
| report-Q14-8 | 51.92 | 80.37 | 50.26 | 1.01× | 1.52× | 14/24 | 23/24 |
| pairs-shuffled | 21.94 | 30.37 | 22.39 | 0.99× | 1.34× | 10/24 | 22/24 |
| pairs-runs | 7.65 | 16.72 | 7.62 | 1.03× | 2.18× | 14/24 | 24/24 |
| pairs-refresh | 27.63 | 38.68 | 28.27 | 0.99× | 1.44× | 12/24 | 24/24 |
| pairs-quantity | 646.16 | 636.37 | 642.56 | 1.04× | 1.02× | 13/24 | 13/24 |
| pairs-engine | 21.64 | 38.62 | 21.55 | 1.00× | 1.75× | 12/24 | 23/24 |
| pairs-regions | 21.94 | 17.57 | 22.37 | 0.98× | 0.78× | 10/24 | 0/24 |
| pairs-taxi | 183.42 | 106.33 | 174.70 | 1.02× | 0.59× | 14/24 | 0/24 |
| pairs-counter | 16.39 | 33.80 | 16.87 | 0.99× | 1.94× | 9/24 | 23/24 |
| distinct-hot | 9.36 | 17.48 | 9.02 | 1.03× | 1.94× | 14/24 | 24/24 |
| distinct-sparse | 5.88 | 6.53 | 5.92 | 1.01× | 1.12× | 14/24 | 21/24 |
| distinct-wide | 10.29 | 18.03 | 10.93 | 0.97× | 1.85× | 10/24 | 21/24 |
| distinct-one | 23.90 | 29.02 | 25.13 | 0.95× | 1.17× | 10/24 | 21/24 |

[stream46-a](stream46-a.csv) · [stream46-b](stream46-b.csv)

