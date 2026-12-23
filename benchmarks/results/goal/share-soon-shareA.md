### share-soon versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 425.27 | 1032.51 | 447.59 | 0.97× | 2.19× | 9/20 | 20/20 |
| report-Q15-100 | 380.18 | 707.76 | 371.14 | 1.02× | 1.66× | 11/20 | 19/20 |
| report-Q11-100 | 50.57 | 118.48 | 50.84 | 0.99× | 2.28× | 8/20 | 19/20 |
| report-Q14-8 | 47.87 | 80.63 | 43.36 | 1.11× | 1.88× | 18/20 | 20/20 |
| report-Q15-8 | 52.60 | 66.14 | 48.78 | 1.11× | 1.32× | 15/20 | 19/20 |
| report-Q11-8 | 9.15 | 12.80 | 9.11 | 0.98× | 1.37× | 9/20 | 20/20 |
| mix-high | 16.19 | 11.92 | 16.21 | 1.02× | 0.72× | 11/20 | 1/20 |
| mix-dense | 10.86 | 5.75 | 10.89 | 0.99× | 0.54× | 8/20 | 0/20 |
| mix-low | 15.86 | 12.24 | 18.02 | 1.00× | 0.72× | 10/20 | 0/20 |
| mix-long | 15.97 | 16.68 | 16.19 | 1.00× | 0.95× | 8/20 | 7/20 |
| mix-many | 17.53 | 12.21 | 17.24 | 1.00× | 0.70× | 9/20 | 0/20 |
| mix-both | 15.57 | 10.22 | 15.62 | 1.00× | 0.65× | 10/20 | 0/20 |
| composite-sparse | 5.27 | 5.79 | 5.29 | 1.01× | 1.11× | 11/20 | 18/20 |
| composite-one | 19.68 | 18.53 | 19.67 | 1.04× | 0.95× | 13/20 | 5/20 |
| composite-hot | 6.14 | 7.88 | 6.18 | 0.99× | 1.26× | 9/20 | 19/20 |
| composite-wide | 33.46 | 24.79 | 35.81 | 0.96× | 0.68× | 8/20 | 1/20 |
| distinct-one | 24.96 | 32.05 | 26.14 | 1.00× | 1.24× | 10/20 | 18/20 |
| distinct-wide | 11.20 | 19.84 | 11.38 | 0.97× | 1.83× | 8/20 | 20/20 |
| distinct-hot | 11.90 | 23.55 | 12.46 | 0.96× | 1.93× | 8/20 | 19/20 |
| distinct-sparse | 6.37 | 7.31 | 6.56 | 0.97× | 1.08× | 7/20 | 13/20 |
| users8 | 10.22 | 28.00 | 10.16 | 0.99× | 2.67× | 10/20 | 20/20 |
| phrases8 | 29.21 | 40.05 | 31.02 | 0.96× | 1.31× | 6/20 | 17/20 |
| top8 | 34.09 | 50.05 | 35.22 | 0.97× | 1.30× | 5/20 | 19/20 |

[share48-a](share48-a.csv)

