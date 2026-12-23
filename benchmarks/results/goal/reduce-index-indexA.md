### reduce-index versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 222.28 | 410.60 | 195.35 | 1.15× | 2.13× | 12/12 | 12/12 |
| report-Q11-100 | 52.85 | 135.31 | 51.99 | 1.01× | 2.52× | 7/12 | 12/12 |
| report-Q14-100 | 531.23 | 1090.36 | 553.63 | 0.96× | 1.84× | 6/12 | 12/12 |
| report-Q9-8 | 32.23 | 39.17 | 34.63 | 0.88× | 1.26× | 3/12 | 7/12 |
| report-Q11-8 | 10.52 | 15.72 | 11.15 | 1.00× | 1.54× | 6/12 | 12/12 |
| report-Q14-8 | 44.93 | 76.47 | 47.12 | 0.97× | 1.60× | 4/12 | 12/12 |
| pairs-runs | 8.35 | 18.32 | 7.61 | 0.97× | 2.19× | 5/12 | 12/12 |
| pairs-shuffled | 22.10 | 29.36 | 19.62 | 1.11× | 1.46× | 10/12 | 11/12 |
| pairs-taxi | 197.99 | 117.15 | 184.70 | 1.08× | 0.57× | 10/12 | 0/12 |
| pairs-quantity | 830.99 | 996.84 | 837.06 | 0.88× | 0.92× | 5/12 | 3/12 |
| pairs-regions | 25.26 | 22.05 | 25.27 | 1.03× | 0.87× | 7/12 | 1/12 |
| pairs-engine | 21.60 | 37.19 | 18.70 | 1.12× | 1.86× | 9/12 | 11/12 |
| pairs-counter | 25.48 | 45.72 | 28.84 | 0.94× | 1.96× | 4/12 | 10/12 |
| pairs-refresh | 133.29 | 77.25 | 89.22 | 1.04× | 1.08× | 7/12 | 6/12 |
| distinct-wide | 17.81 | 26.82 | 14.31 | 1.25× | 2.01× | 9/12 | 12/12 |
| distinct-sparse | 8.16 | 7.77 | 8.42 | 0.94× | 0.97× | 4/12 | 4/12 |
| distinct-hot | 9.96 | 20.56 | 9.28 | 1.11× | 2.26× | 10/12 | 12/12 |
| users8 | 10.27 | 28.25 | 11.06 | 0.91× | 2.59× | 4/12 | 12/12 |
| distinct-one | 24.72 | 30.95 | 27.29 | 0.98× | 1.12× | 5/12 | 9/12 |
| report-Q15-8 | 153.40 | 204.31 | 174.05 | 0.98× | 0.87× | 6/12 | 5/12 |

[index48-a](index48-a.csv)

