### id-refs versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| composite-hot | 6.00 | 7.48 | 5.90 | 1.02× | 1.32× | 8/12 | 12/12 |
| composite-sparse | 4.99 | 6.19 | 4.92 | 1.00× | 1.26× | 5/12 | 11/12 |
| composite-wide | 29.48 | 23.23 | 27.62 | 1.02× | 0.81× | 6/12 | 2/12 |
| composite-one | 18.26 | 18.01 | 18.67 | 0.97× | 0.96× | 5/12 | 4/12 |
| mix-many | 17.22 | 12.04 | 17.34 | 1.04× | 0.67× | 8/12 | 0/12 |
| mix-both | 14.84 | 9.84 | 14.86 | 0.99× | 0.65× | 6/12 | 0/12 |
| mix-long | 15.75 | 15.65 | 16.10 | 0.99× | 0.94× | 5/12 | 2/12 |
| mix-dense | 11.09 | 6.08 | 11.05 | 0.98× | 0.53× | 5/12 | 0/12 |
| Q37 URL ranking | 26.27 | 53.49 | 26.18 | 1.02× | 2.05× | 8/12 | 11/12 |
| report-Q15-8 | 45.91 | 58.84 | 46.76 | 1.02× | 1.26× | 8/12 | 12/12 |
| mix-low | 15.08 | 10.46 | 14.79 | 1.02× | 0.69× | 8/12 | 0/12 |
| mix-high | 15.43 | 11.63 | 16.12 | 0.97× | 0.67× | 4/12 | 0/12 |
| pairs-shuffled | 20.41 | 29.32 | 21.28 | 1.01× | 1.40× | 6/12 | 12/12 |
| pairs-taxi | 176.40 | 119.69 | 179.06 | 0.99× | 0.64× | 6/12 | 1/12 |
| distinct-wide | 8.69 | 17.45 | 9.09 | 0.92× | 1.91× | 5/12 | 12/12 |
| distinct-hot | 9.02 | 17.30 | 8.54 | 1.06× | 1.98× | 9/12 | 12/12 |
| distinct-sparse | 6.50 | 7.11 | 6.29 | 1.01× | 1.15× | 7/12 | 10/12 |
| distinct-one | 21.90 | 27.77 | 22.15 | 0.99× | 1.26× | 4/12 | 12/12 |
| degree-common | 10.43 | 15.34 | 11.39 | 1.02× | 1.33× | 6/12 | 12/12 |
| degree-unique | 23.58 | 26.55 | 23.44 | 1.02× | 1.12× | 7/12 | 12/12 |
| degree-paired | 19.02 | 18.50 | 18.38 | 1.04× | 1.04× | 7/12 | 7/12 |
| degree-single | 18.19 | 17.96 | 18.14 | 1.02× | 0.96× | 7/12 | 4/12 |
| report-Q9-8 | 24.39 | 36.63 | 25.56 | 0.98× | 1.29× | 5/12 | 12/12 |
| report-Q11-8 | 9.67 | 14.54 | 9.25 | 1.13× | 1.77× | 9/12 | 12/12 |
| report-Q14-8 | 42.96 | 74.38 | 43.35 | 1.01× | 1.74× | 8/12 | 12/12 |
| report-Q15-100 | 336.75 | 623.06 | 386.88 | 0.96× | 1.67× | 5/12 | 12/12 |
| report-Q11-100 | 51.00 | 129.25 | 44.85 | 1.16× | 2.84× | 12/12 | 12/12 |
| report-Q14-100 | 406.72 | 922.18 | 486.20 | 0.81× | 2.08× | 4/12 | 12/12 |

[byteid48-b](byteid48-b.csv)

