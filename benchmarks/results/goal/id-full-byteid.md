### id-full versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 412.26 | 944.16 | 396.76 | 1.05× | 2.32× | 15/24 | 22/24 |
| report-Q11-100 | 50.90 | 128.91 | 45.38 | 1.13× | 2.77× | 19/24 | 24/24 |
| report-Q15-100 | 361.06 | 615.75 | 371.49 | 0.96× | 1.59× | 11/24 | 23/24 |
| report-Q14-8 | 42.94 | 74.17 | 42.63 | 0.99× | 1.72× | 11/24 | 24/24 |
| report-Q11-8 | 10.00 | 14.63 | 9.11 | 1.07× | 1.70× | 18/24 | 23/24 |
| report-Q9-8 | 23.84 | 32.91 | 23.89 | 0.99× | 1.35× | 11/24 | 23/24 |
| degree-single | 18.05 | 17.18 | 17.55 | 1.04× | 1.00× | 14/24 | 12/24 |
| degree-paired | 19.02 | 18.94 | 19.35 | 0.97× | 0.98× | 11/24 | 9/24 |
| degree-unique | 23.38 | 28.39 | 23.10 | 1.03× | 1.15× | 13/24 | 21/24 |
| degree-common | 12.32 | 15.50 | 12.29 | 1.03× | 1.33× | 12/24 | 24/24 |
| distinct-one | 21.88 | 26.99 | 21.90 | 1.00× | 1.23× | 12/24 | 23/24 |
| distinct-sparse | 6.45 | 6.87 | 6.15 | 1.04× | 1.12× | 15/24 | 20/24 |
| distinct-hot | 9.02 | 17.36 | 8.79 | 1.01× | 1.97× | 13/24 | 24/24 |
| distinct-wide | 8.57 | 18.01 | 10.51 | 0.93× | 1.80× | 9/24 | 24/24 |
| pairs-taxi | 169.61 | 120.84 | 187.20 | 0.98× | 0.61× | 9/24 | 2/24 |
| pairs-shuffled | 20.29 | 28.59 | 20.06 | 1.01× | 1.43× | 17/24 | 24/24 |
| mix-high | 15.06 | 10.99 | 15.05 | 1.00× | 0.71× | 10/24 | 1/24 |
| mix-low | 15.39 | 10.95 | 15.58 | 0.98× | 0.68× | 10/24 | 0/24 |
| report-Q15-8 | 46.01 | 59.25 | 46.16 | 1.01× | 1.31× | 14/24 | 24/24 |
| Q37 URL ranking | 26.91 | 54.70 | 25.93 | 1.04× | 2.08× | 20/24 | 24/24 |
| mix-dense | 10.88 | 5.87 | 10.79 | 0.98× | 0.53× | 11/24 | 0/24 |
| mix-long | 15.82 | 16.40 | 15.39 | 1.02× | 1.03× | 12/24 | 13/24 |
| mix-both | 15.18 | 10.06 | 14.90 | 0.99× | 0.66× | 11/24 | 0/24 |
| mix-many | 17.80 | 12.19 | 17.84 | 1.04× | 0.68× | 15/24 | 0/24 |
| composite-one | 18.54 | 18.05 | 19.43 | 0.98× | 0.94× | 10/24 | 9/24 |
| composite-wide | 27.32 | 19.94 | 27.98 | 1.03× | 0.69× | 14/24 | 1/24 |
| composite-sparse | 5.02 | 6.00 | 5.06 | 1.00× | 1.20× | 12/24 | 24/24 |
| composite-hot | 5.86 | 7.38 | 5.83 | 0.99× | 1.27× | 12/24 | 23/24 |

[byteid48-a](byteid48-a.csv) · [byteid48-b](byteid48-b.csv)

