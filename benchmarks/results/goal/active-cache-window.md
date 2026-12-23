### active-cache versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 255.77 | 525.37 | 238.89 | 1.05× | 2.09× | 28/40 | 39/40 |
| report-Q11-100 | 55.29 | 141.33 | 55.12 | 0.98× | 2.35× | 17/40 | 40/40 |
| report-Q14-100 | 434.30 | 1027.80 | 439.87 | 0.99× | 2.26× | 19/40 | 40/40 |
| report-Q9-8 | 26.99 | 35.50 | 27.23 | 1.01× | 1.27× | 21/40 | 37/40 |
| report-Q11-8 | 9.69 | 13.78 | 9.50 | 0.99× | 1.39× | 17/40 | 40/40 |
| report-Q14-8 | 45.99 | 83.29 | 46.89 | 1.00× | 1.67× | 19/40 | 38/40 |
| pairs-runs | 7.76 | 17.01 | 8.05 | 0.99× | 2.16× | 18/40 | 40/40 |
| pairs-shuffled | 22.14 | 30.70 | 20.27 | 1.12× | 1.48× | 34/40 | 39/40 |
| pairs-taxi | 212.38 | 108.36 | 92.63 | 1.98× | 1.15× | 40/40 | 30/40 |
| pairs-quantity | 682.58 | 681.09 | 689.24 | 0.94× | 0.95× | 16/40 | 15/40 |
| pairs-regions | 24.10 | 19.59 | 19.79 | 1.18× | 0.96× | 33/40 | 13/40 |
| pairs-engine | 22.58 | 40.57 | 21.97 | 1.02× | 1.86× | 21/40 | 40/40 |
| pairs-counter | 16.90 | 33.97 | 16.64 | 1.02× | 2.06× | 24/40 | 40/40 |
| pairs-refresh | 30.80 | 44.36 | 24.67 | 1.26× | 1.71× | 34/40 | 36/40 |
| distinct-wide | 12.17 | 19.89 | 11.89 | 1.06× | 1.69× | 22/40 | 39/40 |
| distinct-sparse | 6.70 | 7.33 | 6.77 | 1.04× | 1.09× | 23/40 | 29/40 |
| distinct-hot | 10.43 | 20.83 | 10.03 | 1.04× | 2.10× | 29/40 | 37/40 |
| users8 | 10.39 | 28.14 | 10.32 | 0.99× | 2.61× | 19/40 | 40/40 |
| distinct-one | 24.05 | 31.37 | 23.87 | 1.01× | 1.25× | 23/40 | 37/40 |
| report-Q15-8 | 51.35 | 69.05 | 50.43 | 0.99× | 1.28× | 18/40 | 34/40 |
| degree-single | 19.06 | 20.27 | 18.13 | 1.04× | 1.07× | 26/40 | 30/40 |
| degree-common | 12.82 | 17.91 | 12.46 | 1.04× | 1.43× | 23/40 | 39/40 |
| degree-unique | 22.95 | 30.57 | 23.98 | 0.96× | 1.20× | 12/40 | 38/40 |

[window48-a](window48-a.csv) · [window48-b](window48-b.csv)

