### reduce-offset versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 222.28 | 410.60 | 225.48 | 0.97× | 1.92× | 4/12 | 12/12 |
| report-Q11-100 | 52.85 | 135.31 | 52.43 | 1.02× | 2.69× | 8/12 | 12/12 |
| report-Q14-100 | 531.23 | 1090.36 | 741.69 | 1.01× | 1.98× | 6/12 | 9/12 |
| report-Q9-8 | 32.23 | 39.17 | 33.76 | 0.91× | 1.26× | 3/12 | 10/12 |
| report-Q11-8 | 10.52 | 15.72 | 11.42 | 0.92× | 1.45× | 3/12 | 12/12 |
| report-Q14-8 | 44.93 | 76.47 | 45.58 | 0.99× | 1.60× | 5/12 | 12/12 |
| pairs-runs | 8.35 | 18.32 | 8.09 | 1.03× | 2.21× | 7/12 | 12/12 |
| pairs-shuffled | 22.10 | 29.36 | 20.67 | 1.06× | 1.43× | 10/12 | 12/12 |
| pairs-taxi | 197.99 | 117.15 | 224.53 | 1.14× | 0.56× | 8/12 | 1/12 |
| pairs-quantity | 830.99 | 996.84 | 915.55 | 0.86× | 0.75× | 5/12 | 2/12 |
| pairs-regions | 25.26 | 22.05 | 24.71 | 1.04× | 0.85× | 7/12 | 1/12 |
| pairs-engine | 21.60 | 37.19 | 21.53 | 1.02× | 1.68× | 7/12 | 11/12 |
| pairs-counter | 25.48 | 45.72 | 23.16 | 0.94× | 1.80× | 4/12 | 10/12 |
| pairs-refresh | 133.29 | 77.25 | 79.20 | 1.18× | 1.31× | 9/12 | 8/12 |
| distinct-wide | 17.81 | 26.82 | 14.35 | 1.14× | 1.85× | 9/12 | 11/12 |
| distinct-sparse | 8.16 | 7.77 | 7.19 | 0.98× | 1.10× | 6/12 | 7/12 |
| distinct-hot | 9.96 | 20.56 | 10.23 | 0.98× | 1.96× | 4/12 | 12/12 |
| users8 | 10.27 | 28.25 | 10.34 | 1.00× | 2.63× | 6/12 | 12/12 |
| distinct-one | 24.72 | 30.95 | 25.41 | 1.01× | 1.20× | 6/12 | 10/12 |
| report-Q15-8 | 153.40 | 204.31 | 139.09 | 1.27× | 1.39× | 8/12 | 8/12 |

[index48-a](index48-a.csv)

