### append-ahead versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 222.30 | 454.88 | 236.72 | 0.99× | 1.88× | 20/40 | 37/40 |
| report-Q11-100 | 50.98 | 116.14 | 49.79 | 1.00× | 2.29× | 19/40 | 40/40 |
| report-Q14-100 | 406.65 | 1008.56 | 391.48 | 1.06× | 2.32× | 25/40 | 40/40 |
| report-Q9-8 | 26.45 | 34.78 | 26.85 | 1.00× | 1.24× | 17/40 | 37/40 |
| report-Q11-8 | 9.16 | 13.51 | 9.40 | 1.00× | 1.41× | 20/40 | 39/40 |
| report-Q14-8 | 46.77 | 81.17 | 47.03 | 1.02× | 1.70× | 25/40 | 40/40 |
| pairs-runs | 7.82 | 17.66 | 8.07 | 1.01× | 2.24× | 21/40 | 40/40 |
| pairs-shuffled | 22.05 | 29.37 | 22.41 | 1.01× | 1.33× | 23/40 | 36/40 |
| pairs-taxi | 181.55 | 100.16 | 172.10 | 1.00× | 0.59× | 21/40 | 0/40 |
| pairs-quantity | 589.09 | 628.52 | 637.99 | 0.94× | 0.98× | 15/40 | 18/40 |
| pairs-regions | 22.16 | 18.21 | 22.47 | 0.98× | 0.82× | 18/40 | 4/40 |
| pairs-engine | 20.75 | 37.17 | 21.31 | 1.00× | 1.74× | 21/40 | 39/40 |
| pairs-counter | 17.13 | 33.61 | 17.32 | 0.99× | 1.90× | 16/40 | 40/40 |
| pairs-refresh | 25.63 | 36.29 | 26.52 | 1.01× | 1.37× | 23/40 | 39/40 |
| distinct-wide | 11.04 | 19.58 | 10.76 | 1.04× | 1.84× | 26/40 | 38/40 |
| distinct-sparse | 5.90 | 6.39 | 5.63 | 1.03× | 1.12× | 26/40 | 38/40 |
| distinct-hot | 9.09 | 18.23 | 8.99 | 1.03× | 2.01× | 29/40 | 40/40 |
| users8 | 9.66 | 23.64 | 9.45 | 1.03× | 2.49× | 24/40 | 40/40 |
| distinct-one | 23.70 | 29.41 | 23.03 | 1.02× | 1.24× | 23/40 | 38/40 |
| report-Q15-8 | 48.58 | 60.95 | 48.97 | 0.99× | 1.25× | 16/40 | 38/40 |

[append48-a](append48-a.csv) · [append48-b](append48-b.csv)

