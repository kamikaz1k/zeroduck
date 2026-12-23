### stamp-index versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 247.36 | 460.16 | 224.81 | 1.12× | 2.02× | 26/40 | 38/40 |
| report-Q11-100 | 51.35 | 117.02 | 51.33 | 1.00× | 2.27× | 20/40 | 39/40 |
| report-Q14-100 | 421.24 | 1121.55 | 426.74 | 0.99× | 2.42× | 19/40 | 38/40 |
| report-Q9-8 | 27.71 | 35.59 | 29.83 | 1.00× | 1.29× | 20/40 | 38/40 |
| report-Q11-8 | 10.01 | 13.58 | 9.27 | 1.07× | 1.52× | 27/40 | 40/40 |
| report-Q14-8 | 46.84 | 79.96 | 47.43 | 0.99× | 1.61× | 18/40 | 40/40 |
| pairs-runs | 7.80 | 17.28 | 7.82 | 1.02× | 2.25× | 26/40 | 40/40 |
| pairs-shuffled | 24.16 | 36.55 | 21.57 | 1.07× | 1.47× | 30/40 | 37/40 |
| pairs-taxi | 175.14 | 104.57 | 170.47 | 1.02× | 0.59× | 23/40 | 2/40 |
| pairs-quantity | 621.80 | 607.69 | 599.97 | 1.02× | 0.96× | 22/40 | 15/40 |
| pairs-regions | 22.29 | 19.56 | 21.40 | 1.06× | 0.87× | 31/40 | 8/40 |
| pairs-engine | 20.96 | 36.83 | 19.75 | 1.04× | 1.79× | 31/40 | 39/40 |
| pairs-counter | 15.86 | 32.09 | 15.66 | 1.01× | 2.00× | 22/40 | 40/40 |
| pairs-refresh | 25.20 | 36.47 | 24.74 | 1.04× | 1.46× | 27/40 | 36/40 |
| distinct-wide | 10.06 | 16.91 | 9.07 | 1.02× | 1.86× | 22/40 | 40/40 |
| distinct-sparse | 5.96 | 6.77 | 5.92 | 1.03× | 1.16× | 24/40 | 34/40 |
| distinct-hot | 9.51 | 18.59 | 9.10 | 1.05× | 2.06× | 28/40 | 40/40 |
| users8 | 9.60 | 24.14 | 9.52 | 1.01× | 2.57× | 23/40 | 40/40 |
| distinct-one | 24.01 | 30.13 | 24.12 | 1.01× | 1.25× | 21/40 | 36/40 |
| report-Q15-8 | 48.78 | 58.99 | 48.58 | 1.00× | 1.20× | 20/40 | 40/40 |

[stamp48-a](stamp48-a.csv) · [stamp48-b](stamp48-b.csv)

