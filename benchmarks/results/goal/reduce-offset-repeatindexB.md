### reduce-offset versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-8 | 52.61 | 63.57 | 53.26 | 1.05× | 1.18× | 7/12 | 12/12 |
| distinct-one | 25.15 | 32.00 | 23.87 | 1.04× | 1.32× | 7/12 | 12/12 |
| users8 | 9.81 | 24.17 | 9.86 | 0.96× | 2.48× | 4/12 | 12/12 |
| distinct-hot | 11.80 | 22.30 | 11.38 | 1.02× | 1.94× | 6/12 | 12/12 |
| distinct-sparse | 6.36 | 6.50 | 5.91 | 1.06× | 1.13× | 8/12 | 12/12 |
| distinct-wide | 10.64 | 18.71 | 12.27 | 1.02× | 1.66× | 7/12 | 12/12 |
| pairs-refresh | 27.10 | 39.37 | 27.83 | 1.02× | 1.46× | 7/12 | 11/12 |
| pairs-counter | 16.85 | 31.99 | 15.78 | 1.05× | 1.98× | 9/12 | 12/12 |
| pairs-engine | 22.74 | 40.53 | 21.55 | 1.02× | 1.86× | 9/12 | 11/12 |
| pairs-regions | 20.90 | 16.94 | 20.74 | 1.00× | 0.80× | 6/12 | 1/12 |
| pairs-quantity | 596.34 | 567.58 | 564.57 | 1.06× | 0.91× | 7/12 | 4/12 |
| pairs-taxi | 175.38 | 106.47 | 223.15 | 0.85× | 0.53× | 4/12 | 0/12 |
| pairs-shuffled | 22.61 | 30.56 | 21.76 | 1.06× | 1.37× | 8/12 | 9/12 |
| pairs-runs | 7.32 | 16.34 | 7.12 | 1.04× | 2.28× | 10/12 | 12/12 |
| report-Q14-8 | 46.97 | 85.01 | 54.65 | 0.96× | 1.68× | 2/12 | 12/12 |
| report-Q11-8 | 10.36 | 13.75 | 10.02 | 1.04× | 1.38× | 9/12 | 12/12 |
| report-Q9-8 | 26.22 | 34.18 | 25.51 | 1.01× | 1.36× | 8/12 | 12/12 |
| report-Q14-100 | 458.54 | 947.42 | 419.69 | 1.09× | 2.23× | 9/12 | 12/12 |
| report-Q11-100 | 62.17 | 178.08 | 59.60 | 1.02× | 2.80× | 8/12 | 12/12 |
| report-Q9-100 | 288.67 | 552.59 | 241.92 | 1.16× | 2.12× | 10/12 | 12/12 |

[repeatindex48-b](repeatindex48-b.csv)

