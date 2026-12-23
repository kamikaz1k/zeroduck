### log-slim versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-8 | 53.03 | 57.87 | 52.26 | 1.00× | 1.08× | 6/12 | 10/12 |
| distinct-one | 22.76 | 26.97 | 22.30 | 1.01× | 1.22× | 9/12 | 12/12 |
| users8 | 9.64 | 23.60 | 9.61 | 0.99× | 2.46× | 5/12 | 12/12 |
| distinct-hot | 9.20 | 17.68 | 9.01 | 0.99× | 1.96× | 5/12 | 12/12 |
| distinct-sparse | 5.84 | 6.38 | 5.73 | 1.03× | 1.11× | 9/12 | 12/12 |
| distinct-wide | 9.88 | 17.54 | 11.28 | 0.98× | 1.56× | 4/12 | 12/12 |
| pairs-refresh | 24.92 | 35.35 | 25.76 | 1.02× | 1.44× | 6/12 | 12/12 |
| pairs-counter | 15.68 | 29.98 | 15.56 | 1.01× | 1.92× | 8/12 | 12/12 |
| pairs-engine | 20.19 | 35.11 | 19.79 | 1.02× | 1.76× | 8/12 | 12/12 |
| pairs-regions | 21.28 | 16.56 | 20.80 | 1.02× | 0.79× | 8/12 | 1/12 |
| pairs-quantity | 668.26 | 560.78 | 659.67 | 1.01× | 0.84× | 7/12 | 3/12 |
| pairs-taxi | 172.72 | 96.43 | 160.32 | 1.05× | 0.61× | 8/12 | 0/12 |
| pairs-shuffled | 20.88 | 28.29 | 20.70 | 1.02× | 1.34× | 8/12 | 12/12 |
| pairs-runs | 7.55 | 16.31 | 7.66 | 0.98× | 2.23× | 5/12 | 12/12 |
| report-Q14-8 | 48.90 | 74.63 | 49.25 | 0.98× | 1.49× | 4/12 | 11/12 |
| report-Q11-8 | 9.34 | 13.88 | 9.17 | 1.01× | 1.42× | 7/12 | 11/12 |
| report-Q9-8 | 25.73 | 31.76 | 25.42 | 1.00× | 1.25× | 6/12 | 11/12 |
| report-Q14-100 | 452.14 | 1067.47 | 495.99 | 0.96× | 2.12× | 4/12 | 12/12 |
| report-Q11-100 | 57.49 | 126.97 | 60.96 | 0.99× | 2.25× | 6/12 | 12/12 |
| report-Q9-100 | 242.20 | 501.85 | 226.28 | 1.12× | 2.18× | 8/12 | 12/12 |

[slim47-b](slim47-b.csv)

