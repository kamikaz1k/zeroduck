### append-fall versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 222.30 | 454.88 | 210.15 | 1.02× | 1.99× | 25/40 | 40/40 |
| report-Q11-100 | 50.98 | 116.14 | 51.20 | 1.00× | 2.25× | 17/40 | 40/40 |
| report-Q14-100 | 406.65 | 1008.56 | 395.69 | 1.04× | 2.41× | 23/40 | 40/40 |
| report-Q9-8 | 26.45 | 34.78 | 27.32 | 1.00× | 1.25× | 20/40 | 36/40 |
| report-Q11-8 | 9.16 | 13.51 | 9.37 | 0.98× | 1.43× | 17/40 | 35/40 |
| report-Q14-8 | 46.77 | 81.17 | 47.15 | 1.01× | 1.65× | 22/40 | 40/40 |
| pairs-runs | 7.82 | 17.66 | 8.05 | 0.99× | 2.20× | 16/40 | 39/40 |
| pairs-shuffled | 22.05 | 29.37 | 21.55 | 1.02× | 1.37× | 25/40 | 38/40 |
| pairs-taxi | 181.55 | 100.16 | 175.57 | 1.00× | 0.57× | 20/40 | 0/40 |
| pairs-quantity | 589.09 | 628.52 | 636.84 | 0.90× | 0.97× | 14/40 | 18/40 |
| pairs-regions | 22.16 | 18.21 | 22.55 | 0.99× | 0.82× | 17/40 | 4/40 |
| pairs-engine | 20.75 | 37.17 | 20.44 | 1.00× | 1.74× | 21/40 | 39/40 |
| pairs-counter | 17.13 | 33.61 | 17.37 | 0.98× | 1.89× | 15/40 | 39/40 |
| pairs-refresh | 25.63 | 36.29 | 25.70 | 1.01× | 1.39× | 22/40 | 38/40 |
| distinct-wide | 11.04 | 19.58 | 11.18 | 0.97× | 1.94× | 18/40 | 40/40 |
| distinct-sparse | 5.90 | 6.39 | 5.75 | 1.02× | 1.11× | 23/40 | 35/40 |
| distinct-hot | 9.09 | 18.23 | 9.04 | 1.03× | 2.03× | 25/40 | 40/40 |
| users8 | 9.66 | 23.64 | 9.41 | 1.04× | 2.50× | 25/40 | 40/40 |
| distinct-one | 23.70 | 29.41 | 23.41 | 1.01× | 1.24× | 21/40 | 37/40 |
| report-Q15-8 | 48.58 | 60.95 | 49.12 | 0.99× | 1.21× | 19/40 | 36/40 |

[append48-a](append48-a.csv) · [append48-b](append48-b.csv)

