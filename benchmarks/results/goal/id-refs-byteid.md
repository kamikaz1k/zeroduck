### id-refs versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 412.26 | 944.16 | 486.20 | 0.91× | 2.06× | 9/24 | 23/24 |
| report-Q11-100 | 50.90 | 128.91 | 44.52 | 1.17× | 2.84× | 22/24 | 24/24 |
| report-Q15-100 | 361.06 | 615.75 | 369.72 | 0.99× | 1.68× | 11/24 | 24/24 |
| report-Q14-8 | 42.94 | 74.17 | 42.35 | 1.01× | 1.77× | 16/24 | 24/24 |
| report-Q11-8 | 10.00 | 14.63 | 8.52 | 1.14× | 1.73× | 20/24 | 24/24 |
| report-Q9-8 | 23.84 | 32.91 | 24.42 | 0.99× | 1.32× | 9/24 | 24/24 |
| degree-single | 18.05 | 17.18 | 18.17 | 1.01× | 0.95× | 13/24 | 9/24 |
| degree-paired | 19.02 | 18.94 | 18.88 | 1.02× | 1.04× | 15/24 | 14/24 |
| degree-unique | 23.38 | 28.39 | 23.23 | 1.02× | 1.22× | 13/24 | 22/24 |
| degree-common | 12.32 | 15.50 | 12.14 | 1.01× | 1.29× | 12/24 | 24/24 |
| distinct-one | 21.88 | 26.99 | 21.71 | 1.00× | 1.25× | 12/24 | 24/24 |
| distinct-sparse | 6.45 | 6.87 | 6.11 | 1.02× | 1.11× | 15/24 | 20/24 |
| distinct-hot | 9.02 | 17.36 | 8.68 | 1.03× | 1.99× | 14/24 | 24/24 |
| distinct-wide | 8.57 | 18.01 | 10.21 | 0.89× | 1.76× | 9/24 | 24/24 |
| pairs-taxi | 169.61 | 120.84 | 174.23 | 0.99× | 0.64× | 11/24 | 2/24 |
| pairs-shuffled | 20.29 | 28.59 | 20.12 | 1.01× | 1.40× | 13/24 | 24/24 |
| mix-high | 15.06 | 10.99 | 15.35 | 0.98× | 0.71× | 10/24 | 0/24 |
| mix-low | 15.39 | 10.95 | 15.25 | 1.02× | 0.70× | 15/24 | 0/24 |
| report-Q15-8 | 46.01 | 59.25 | 45.96 | 1.02× | 1.28× | 17/24 | 23/24 |
| Q37 URL ranking | 26.91 | 54.70 | 26.69 | 1.04× | 2.06× | 18/24 | 23/24 |
| mix-dense | 10.88 | 5.87 | 10.72 | 0.99× | 0.53× | 11/24 | 0/24 |
| mix-long | 15.82 | 16.40 | 15.95 | 0.99× | 0.97× | 10/24 | 9/24 |
| mix-both | 15.18 | 10.06 | 15.02 | 1.02× | 0.66× | 14/24 | 0/24 |
| mix-many | 17.80 | 12.19 | 18.17 | 1.01× | 0.66× | 13/24 | 0/24 |
| composite-one | 18.54 | 18.05 | 19.04 | 0.97× | 0.93× | 10/24 | 6/24 |
| composite-wide | 27.32 | 19.94 | 26.64 | 1.00× | 0.75× | 11/24 | 2/24 |
| composite-sparse | 5.02 | 6.00 | 5.03 | 1.00× | 1.21× | 11/24 | 23/24 |
| composite-hot | 5.86 | 7.38 | 5.82 | 0.99× | 1.30× | 11/24 | 23/24 |

[byteid48-a](byteid48-a.csv) · [byteid48-b](byteid48-b.csv)

