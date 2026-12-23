### active-page versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 255.77 | 525.37 | 253.51 | 1.04× | 2.08× | 27/40 | 40/40 |
| report-Q11-100 | 55.29 | 141.33 | 59.59 | 0.99× | 2.28× | 19/40 | 40/40 |
| report-Q14-100 | 434.30 | 1027.80 | 471.64 | 0.97× | 2.24× | 19/40 | 40/40 |
| report-Q9-8 | 26.99 | 35.50 | 26.89 | 1.00× | 1.32× | 23/40 | 39/40 |
| report-Q11-8 | 9.69 | 13.78 | 9.88 | 0.98× | 1.39× | 17/40 | 40/40 |
| report-Q14-8 | 45.99 | 83.29 | 47.10 | 0.99× | 1.69× | 15/40 | 39/40 |
| pairs-runs | 7.76 | 17.01 | 8.17 | 0.93× | 2.02× | 9/40 | 40/40 |
| pairs-shuffled | 22.14 | 30.70 | 21.66 | 1.02× | 1.39× | 26/40 | 38/40 |
| pairs-taxi | 212.38 | 108.36 | 103.65 | 1.81× | 1.04× | 37/40 | 26/40 |
| pairs-quantity | 682.58 | 681.09 | 756.83 | 0.91× | 0.91× | 15/40 | 16/40 |
| pairs-regions | 24.10 | 19.59 | 20.08 | 1.19× | 0.97× | 35/40 | 17/40 |
| pairs-engine | 22.58 | 40.57 | 22.23 | 1.02× | 1.85× | 22/40 | 40/40 |
| pairs-counter | 16.90 | 33.97 | 16.84 | 1.00× | 2.06× | 18/40 | 40/40 |
| pairs-refresh | 30.80 | 44.36 | 24.41 | 1.31× | 1.74× | 35/40 | 37/40 |
| distinct-wide | 12.17 | 19.89 | 11.58 | 1.00× | 1.83× | 19/40 | 40/40 |
| distinct-sparse | 6.70 | 7.33 | 6.78 | 0.99× | 1.09× | 18/40 | 27/40 |
| distinct-hot | 10.43 | 20.83 | 10.72 | 0.97× | 1.88× | 13/40 | 38/40 |
| users8 | 10.39 | 28.14 | 10.19 | 0.95× | 2.68× | 17/40 | 40/40 |
| distinct-one | 24.05 | 31.37 | 24.94 | 0.99× | 1.20× | 18/40 | 37/40 |
| report-Q15-8 | 51.35 | 69.05 | 51.87 | 0.99× | 1.28× | 19/40 | 40/40 |
| degree-single | 19.06 | 20.27 | 18.74 | 1.02× | 1.02× | 23/40 | 22/40 |
| degree-common | 12.82 | 17.91 | 13.23 | 0.97× | 1.36× | 18/40 | 39/40 |
| degree-unique | 22.95 | 30.57 | 23.69 | 0.98× | 1.25× | 16/40 | 40/40 |

[window48-a](window48-a.csv) · [window48-b](window48-b.csv)

