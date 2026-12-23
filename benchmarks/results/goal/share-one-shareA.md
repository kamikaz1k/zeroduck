### share-one versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 425.27 | 1032.51 | 452.81 | 1.05× | 2.21× | 10/20 | 20/20 |
| report-Q15-100 | 380.18 | 707.76 | 378.31 | 1.03× | 1.65× | 12/20 | 19/20 |
| report-Q11-100 | 50.57 | 118.48 | 51.62 | 0.97× | 2.32× | 7/20 | 20/20 |
| report-Q14-8 | 47.87 | 80.63 | 46.75 | 1.06× | 1.80× | 13/20 | 19/20 |
| report-Q15-8 | 52.60 | 66.14 | 54.86 | 1.11× | 1.29× | 13/20 | 18/20 |
| report-Q11-8 | 9.15 | 12.80 | 9.24 | 1.00× | 1.39× | 10/20 | 20/20 |
| mix-high | 16.19 | 11.92 | 15.76 | 1.04× | 0.74× | 11/20 | 0/20 |
| mix-dense | 10.86 | 5.75 | 10.62 | 1.02× | 0.55× | 13/20 | 0/20 |
| mix-low | 15.86 | 12.24 | 15.64 | 1.02× | 0.74× | 11/20 | 0/20 |
| mix-long | 15.97 | 16.68 | 16.22 | 1.01× | 0.96× | 10/20 | 9/20 |
| mix-many | 17.53 | 12.21 | 17.92 | 0.98× | 0.66× | 9/20 | 0/20 |
| mix-both | 15.57 | 10.22 | 15.51 | 1.00× | 0.65× | 10/20 | 0/20 |
| composite-sparse | 5.27 | 5.79 | 5.33 | 0.98× | 1.11× | 7/20 | 17/20 |
| composite-one | 19.68 | 18.53 | 19.86 | 0.99× | 0.92× | 8/20 | 5/20 |
| composite-hot | 6.14 | 7.88 | 6.21 | 1.00× | 1.30× | 10/20 | 18/20 |
| composite-wide | 33.46 | 24.79 | 29.77 | 1.07× | 0.75× | 11/20 | 4/20 |
| distinct-one | 24.96 | 32.05 | 25.65 | 0.98× | 1.21× | 5/20 | 17/20 |
| distinct-wide | 11.20 | 19.84 | 13.02 | 0.90× | 1.59× | 8/20 | 19/20 |
| distinct-hot | 11.90 | 23.55 | 12.46 | 0.96× | 1.99× | 8/20 | 19/20 |
| distinct-sparse | 6.37 | 7.31 | 6.44 | 1.04× | 1.09× | 11/20 | 15/20 |
| users8 | 10.22 | 28.00 | 10.68 | 0.99× | 2.67× | 9/20 | 20/20 |
| phrases8 | 29.21 | 40.05 | 32.14 | 0.92× | 1.23× | 5/20 | 17/20 |
| top8 | 34.09 | 50.05 | 33.95 | 1.01× | 1.36× | 11/20 | 19/20 |

[share48-a](share48-a.csv)

