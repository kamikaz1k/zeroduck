### active-probe versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 255.77 | 525.37 | 261.46 | 1.05× | 1.92× | 22/40 | 36/40 |
| report-Q11-100 | 55.29 | 141.33 | 57.56 | 0.96× | 2.35× | 17/40 | 40/40 |
| report-Q14-100 | 434.30 | 1027.80 | 441.44 | 1.04× | 2.28× | 23/40 | 39/40 |
| report-Q9-8 | 26.99 | 35.50 | 26.87 | 1.02× | 1.34× | 24/40 | 38/40 |
| report-Q11-8 | 9.69 | 13.78 | 10.15 | 0.99× | 1.40× | 18/40 | 40/40 |
| report-Q14-8 | 45.99 | 83.29 | 47.78 | 0.99× | 1.64× | 13/40 | 38/40 |
| pairs-runs | 7.76 | 17.01 | 8.40 | 0.94× | 2.04× | 10/40 | 40/40 |
| pairs-shuffled | 22.14 | 30.70 | 22.54 | 0.99× | 1.33× | 18/40 | 40/40 |
| pairs-taxi | 212.38 | 108.36 | 102.84 | 1.87× | 1.03× | 38/40 | 24/40 |
| pairs-quantity | 682.58 | 681.09 | 711.88 | 0.98× | 0.99× | 17/40 | 18/40 |
| pairs-regions | 24.10 | 19.59 | 19.91 | 1.14× | 0.93× | 35/40 | 15/40 |
| pairs-engine | 22.58 | 40.57 | 21.87 | 1.03× | 1.87× | 26/40 | 40/40 |
| pairs-counter | 16.90 | 33.97 | 16.91 | 1.00× | 2.02× | 21/40 | 38/40 |
| pairs-refresh | 30.80 | 44.36 | 27.45 | 1.23× | 1.56× | 30/40 | 39/40 |
| distinct-wide | 12.17 | 19.89 | 12.10 | 1.03× | 1.78× | 21/40 | 37/40 |
| distinct-sparse | 6.70 | 7.33 | 6.63 | 0.99× | 1.11× | 19/40 | 29/40 |
| distinct-hot | 10.43 | 20.83 | 10.01 | 1.03× | 2.03× | 25/40 | 38/40 |
| users8 | 10.39 | 28.14 | 10.48 | 0.99× | 2.67× | 19/40 | 39/40 |
| distinct-one | 24.05 | 31.37 | 23.90 | 1.00× | 1.21× | 23/40 | 34/40 |
| report-Q15-8 | 51.35 | 69.05 | 53.97 | 0.99× | 1.29× | 15/40 | 35/40 |
| degree-single | 19.06 | 20.27 | 18.48 | 1.02× | 1.03× | 22/40 | 27/40 |
| degree-common | 12.82 | 17.91 | 13.50 | 0.97× | 1.41× | 17/40 | 39/40 |
| degree-unique | 22.95 | 30.57 | 23.79 | 0.97× | 1.24× | 13/40 | 37/40 |

[window48-a](window48-a.csv) · [window48-b](window48-b.csv)

