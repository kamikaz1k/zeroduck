### id-refs versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 468.60 | 988.23 | 485.72 | 0.94× | 2.06× | 5/12 | 11/12 |
| report-Q11-100 | 50.90 | 128.44 | 44.11 | 1.19× | 2.81× | 10/12 | 12/12 |
| report-Q15-100 | 362.66 | 595.30 | 365.91 | 1.01× | 1.71× | 6/12 | 12/12 |
| report-Q14-8 | 42.86 | 74.17 | 41.65 | 1.02× | 1.78× | 8/12 | 12/12 |
| report-Q11-8 | 10.17 | 14.64 | 8.49 | 1.15× | 1.67× | 11/12 | 12/12 |
| report-Q9-8 | 23.06 | 31.91 | 23.32 | 0.99× | 1.34× | 4/12 | 12/12 |
| degree-single | 18.01 | 16.39 | 18.32 | 1.00× | 0.95× | 6/12 | 5/12 |
| degree-paired | 18.98 | 20.17 | 18.88 | 1.01× | 1.05× | 8/12 | 7/12 |
| degree-unique | 23.34 | 31.73 | 23.12 | 1.03× | 1.32× | 6/12 | 10/12 |
| degree-common | 12.71 | 15.87 | 12.44 | 1.00× | 1.29× | 6/12 | 12/12 |
| distinct-one | 21.88 | 26.59 | 21.62 | 1.01× | 1.23× | 8/12 | 12/12 |
| distinct-sparse | 6.45 | 6.60 | 6.02 | 1.04× | 1.08× | 8/12 | 10/12 |
| distinct-hot | 9.04 | 18.10 | 8.71 | 0.99× | 2.03× | 5/12 | 12/12 |
| distinct-wide | 8.54 | 18.40 | 11.61 | 0.77× | 1.62× | 4/12 | 12/12 |
| pairs-taxi | 169.61 | 120.84 | 171.33 | 0.99× | 0.62× | 5/12 | 1/12 |
| pairs-shuffled | 20.08 | 27.93 | 19.96 | 1.01× | 1.39× | 7/12 | 12/12 |
| mix-high | 14.75 | 10.89 | 14.82 | 1.00× | 0.73× | 6/12 | 0/12 |
| mix-low | 15.51 | 11.38 | 15.71 | 1.02× | 0.72× | 7/12 | 0/12 |
| report-Q15-8 | 46.02 | 60.37 | 45.41 | 1.03× | 1.30× | 9/12 | 11/12 |
| Q37 URL ranking | 27.58 | 55.31 | 26.79 | 1.06× | 2.06× | 10/12 | 12/12 |
| mix-dense | 10.61 | 5.64 | 10.67 | 1.01× | 0.52× | 6/12 | 0/12 |
| mix-long | 16.04 | 17.38 | 15.83 | 0.99× | 1.01× | 5/12 | 7/12 |
| mix-both | 15.42 | 10.09 | 15.23 | 1.02× | 0.66× | 8/12 | 0/12 |
| mix-many | 18.15 | 12.47 | 20.34 | 0.97× | 0.63× | 5/12 | 0/12 |
| composite-one | 19.87 | 18.05 | 19.82 | 0.98× | 0.91× | 5/12 | 2/12 |
| composite-wide | 24.91 | 17.89 | 24.56 | 0.98× | 0.75× | 5/12 | 0/12 |
| composite-sparse | 5.05 | 5.87 | 5.05 | 1.00× | 1.16× | 6/12 | 12/12 |
| composite-hot | 5.64 | 7.21 | 5.68 | 0.96× | 1.28× | 3/12 | 11/12 |

[byteid48-a](byteid48-a.csv)

