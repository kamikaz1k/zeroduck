### reduce-index versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 247.36 | 460.16 | 221.35 | 1.16× | 2.10× | 33/40 | 40/40 |
| report-Q11-100 | 51.35 | 117.02 | 50.12 | 1.02× | 2.29× | 24/40 | 38/40 |
| report-Q14-100 | 421.24 | 1121.55 | 421.65 | 0.99× | 2.31× | 19/40 | 39/40 |
| report-Q9-8 | 27.71 | 35.59 | 26.92 | 1.01× | 1.32× | 21/40 | 37/40 |
| report-Q11-8 | 10.01 | 13.58 | 9.78 | 1.01× | 1.42× | 21/40 | 37/40 |
| report-Q14-8 | 46.84 | 79.96 | 47.32 | 1.00× | 1.66× | 20/40 | 39/40 |
| pairs-runs | 7.80 | 17.28 | 7.65 | 1.03× | 2.27× | 26/40 | 40/40 |
| pairs-shuffled | 24.16 | 36.55 | 21.17 | 1.10× | 1.54× | 32/40 | 39/40 |
| pairs-taxi | 175.14 | 104.57 | 168.44 | 1.05× | 0.60× | 25/40 | 2/40 |
| pairs-quantity | 621.80 | 607.69 | 594.24 | 1.03× | 0.95× | 22/40 | 14/40 |
| pairs-regions | 22.29 | 19.56 | 21.25 | 1.06× | 0.90× | 31/40 | 6/40 |
| pairs-engine | 20.96 | 36.83 | 19.65 | 1.06× | 1.87× | 33/40 | 40/40 |
| pairs-counter | 15.86 | 32.09 | 15.35 | 1.03× | 2.05× | 31/40 | 40/40 |
| pairs-refresh | 25.20 | 36.47 | 24.59 | 1.05× | 1.44× | 27/40 | 39/40 |
| distinct-wide | 10.06 | 16.91 | 8.64 | 1.12× | 1.99× | 29/40 | 40/40 |
| distinct-sparse | 5.96 | 6.77 | 6.05 | 0.98× | 1.13× | 19/40 | 29/40 |
| distinct-hot | 9.51 | 18.59 | 8.95 | 1.03× | 2.05× | 23/40 | 40/40 |
| users8 | 9.60 | 24.14 | 9.36 | 0.99× | 2.55× | 17/40 | 40/40 |
| distinct-one | 24.01 | 30.13 | 24.13 | 1.01× | 1.23× | 22/40 | 38/40 |
| report-Q15-8 | 48.78 | 58.99 | 48.75 | 1.00× | 1.21× | 21/40 | 40/40 |

[stamp48-a](stamp48-a.csv) · [stamp48-b](stamp48-b.csv)

