### id-full versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| composite-hot | 6.00 | 7.48 | 5.94 | 1.01× | 1.26× | 7/12 | 12/12 |
| composite-sparse | 4.99 | 6.19 | 5.25 | 0.99× | 1.23× | 6/12 | 12/12 |
| composite-wide | 29.48 | 23.23 | 33.31 | 1.04× | 0.69× | 7/12 | 1/12 |
| composite-one | 18.26 | 18.01 | 19.74 | 0.98× | 0.95× | 4/12 | 5/12 |
| mix-many | 17.22 | 12.04 | 16.81 | 1.05× | 0.68× | 7/12 | 0/12 |
| mix-both | 14.84 | 9.84 | 14.69 | 0.99× | 0.66× | 5/12 | 0/12 |
| mix-long | 15.75 | 15.65 | 15.28 | 1.06× | 1.00× | 7/12 | 5/12 |
| mix-dense | 11.09 | 6.08 | 11.47 | 0.96× | 0.53× | 5/12 | 0/12 |
| Q37 URL ranking | 26.27 | 53.49 | 25.39 | 1.03× | 2.08× | 9/12 | 12/12 |
| report-Q15-8 | 45.91 | 58.84 | 46.52 | 1.00× | 1.32× | 7/12 | 12/12 |
| mix-low | 15.08 | 10.46 | 15.21 | 0.97× | 0.66× | 4/12 | 0/12 |
| mix-high | 15.43 | 11.63 | 15.87 | 0.97× | 0.69× | 3/12 | 1/12 |
| pairs-shuffled | 20.41 | 29.32 | 20.24 | 1.02× | 1.46× | 7/12 | 12/12 |
| pairs-taxi | 176.40 | 119.69 | 171.90 | 0.99× | 0.63× | 5/12 | 1/12 |
| distinct-wide | 8.69 | 17.45 | 10.51 | 0.97× | 1.89× | 5/12 | 12/12 |
| distinct-hot | 9.02 | 17.30 | 8.79 | 1.01× | 1.97× | 7/12 | 12/12 |
| distinct-sparse | 6.50 | 7.11 | 6.27 | 1.00× | 1.12× | 6/12 | 11/12 |
| distinct-one | 21.90 | 27.77 | 22.43 | 0.97× | 1.22× | 4/12 | 11/12 |
| degree-common | 10.43 | 15.34 | 11.09 | 1.03× | 1.38× | 6/12 | 12/12 |
| degree-unique | 23.58 | 26.55 | 22.73 | 1.04× | 1.15× | 8/12 | 11/12 |
| degree-paired | 19.02 | 18.50 | 19.35 | 0.96× | 0.92× | 4/12 | 2/12 |
| degree-single | 18.19 | 17.96 | 17.87 | 1.02× | 1.04× | 7/12 | 7/12 |
| report-Q9-8 | 24.39 | 36.63 | 25.55 | 1.00× | 1.35× | 7/12 | 11/12 |
| report-Q11-8 | 9.67 | 14.54 | 8.66 | 1.05× | 1.70× | 7/12 | 11/12 |
| report-Q14-8 | 42.96 | 74.38 | 43.45 | 0.99× | 1.67× | 5/12 | 12/12 |
| report-Q15-100 | 336.75 | 623.06 | 382.40 | 0.89× | 1.45× | 4/12 | 11/12 |
| report-Q11-100 | 51.00 | 129.25 | 44.32 | 1.13× | 2.76× | 9/12 | 12/12 |
| report-Q14-100 | 406.72 | 922.18 | 372.71 | 1.05× | 2.56× | 9/12 | 11/12 |

[byteid48-b](byteid48-b.csv)

