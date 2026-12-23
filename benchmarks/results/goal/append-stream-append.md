### append-stream versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 222.30 | 454.88 | 223.21 | 0.99× | 2.01× | 19/40 | 39/40 |
| report-Q11-100 | 50.98 | 116.14 | 50.65 | 1.00× | 2.28× | 19/40 | 40/40 |
| report-Q14-100 | 406.65 | 1008.56 | 394.40 | 1.04× | 2.33× | 23/40 | 39/40 |
| report-Q9-8 | 26.45 | 34.78 | 27.33 | 0.99× | 1.24× | 20/40 | 38/40 |
| report-Q11-8 | 9.16 | 13.51 | 9.16 | 1.01× | 1.46× | 22/40 | 39/40 |
| report-Q14-8 | 46.77 | 81.17 | 46.76 | 1.02× | 1.71× | 23/40 | 40/40 |
| pairs-runs | 7.82 | 17.66 | 7.80 | 0.99× | 2.17× | 19/40 | 40/40 |
| pairs-shuffled | 22.05 | 29.37 | 21.34 | 1.04× | 1.37× | 24/40 | 37/40 |
| pairs-taxi | 181.55 | 100.16 | 180.81 | 1.00× | 0.56× | 20/40 | 0/40 |
| pairs-quantity | 589.09 | 628.52 | 677.03 | 0.91× | 0.91× | 12/40 | 11/40 |
| pairs-regions | 22.16 | 18.21 | 22.67 | 0.96× | 0.77× | 16/40 | 2/40 |
| pairs-engine | 20.75 | 37.17 | 20.84 | 1.01× | 1.74× | 25/40 | 40/40 |
| pairs-counter | 17.13 | 33.61 | 16.62 | 1.01× | 1.92× | 22/40 | 39/40 |
| pairs-refresh | 25.63 | 36.29 | 26.67 | 1.00× | 1.37× | 19/40 | 36/40 |
| distinct-wide | 11.04 | 19.58 | 10.75 | 0.96× | 1.88× | 19/40 | 40/40 |
| distinct-sparse | 5.90 | 6.39 | 5.80 | 1.00× | 1.10× | 20/40 | 29/40 |
| distinct-hot | 9.09 | 18.23 | 9.16 | 1.01× | 1.96× | 22/40 | 40/40 |
| users8 | 9.66 | 23.64 | 9.46 | 1.05× | 2.53× | 26/40 | 40/40 |
| distinct-one | 23.70 | 29.41 | 23.69 | 1.02× | 1.23× | 21/40 | 38/40 |
| report-Q15-8 | 48.58 | 60.95 | 48.90 | 0.99× | 1.22× | 17/40 | 39/40 |

[append48-a](append48-a.csv) · [append48-b](append48-b.csv)

