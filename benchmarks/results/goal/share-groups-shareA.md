### share-groups versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 425.27 | 1032.51 | 428.38 | 0.98× | 2.29× | 8/20 | 19/20 |
| report-Q15-100 | 380.18 | 707.76 | 375.41 | 1.04× | 1.90× | 13/20 | 20/20 |
| report-Q11-100 | 50.57 | 118.48 | 49.94 | 1.00× | 2.36× | 10/20 | 20/20 |
| report-Q14-8 | 47.87 | 80.63 | 43.84 | 1.12× | 1.87× | 16/20 | 19/20 |
| report-Q15-8 | 52.60 | 66.14 | 52.75 | 1.08× | 1.30× | 15/20 | 18/20 |
| report-Q11-8 | 9.15 | 12.80 | 9.19 | 1.00× | 1.38× | 10/20 | 20/20 |
| mix-high | 16.19 | 11.92 | 15.73 | 1.04× | 0.74× | 12/20 | 0/20 |
| mix-dense | 10.86 | 5.75 | 10.67 | 0.99× | 0.54× | 9/20 | 0/20 |
| mix-low | 15.86 | 12.24 | 16.86 | 1.00× | 0.73× | 10/20 | 1/20 |
| mix-long | 15.97 | 16.68 | 15.80 | 1.00× | 0.97× | 10/20 | 9/20 |
| mix-many | 17.53 | 12.21 | 16.84 | 1.00× | 0.65× | 9/20 | 0/20 |
| mix-both | 15.57 | 10.22 | 15.77 | 0.98× | 0.65× | 7/20 | 1/20 |
| composite-sparse | 5.27 | 5.79 | 5.36 | 0.99× | 1.10× | 8/20 | 20/20 |
| composite-one | 19.68 | 18.53 | 20.40 | 0.99× | 0.93× | 7/20 | 6/20 |
| composite-hot | 6.14 | 7.88 | 6.44 | 0.98× | 1.22× | 7/20 | 20/20 |
| composite-wide | 33.46 | 24.79 | 29.77 | 1.05× | 0.72× | 12/20 | 3/20 |
| distinct-one | 24.96 | 32.05 | 24.73 | 0.98× | 1.31× | 6/20 | 20/20 |
| distinct-wide | 11.20 | 19.84 | 11.93 | 1.01× | 1.87× | 10/20 | 20/20 |
| distinct-hot | 11.90 | 23.55 | 11.03 | 1.00× | 2.21× | 10/20 | 20/20 |
| distinct-sparse | 6.37 | 7.31 | 6.56 | 0.93× | 1.08× | 6/20 | 14/20 |
| users8 | 10.22 | 28.00 | 11.55 | 0.93× | 2.67× | 7/20 | 20/20 |
| phrases8 | 29.21 | 40.05 | 30.21 | 0.99× | 1.33× | 9/20 | 18/20 |
| top8 | 34.09 | 50.05 | 35.32 | 1.00× | 1.32× | 9/20 | 19/20 |

[share48-a](share48-a.csv)

