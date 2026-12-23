### share-one versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| top8 | 32.96 | 42.55 | 33.41 | 1.00× | 1.27× | 11/20 | 20/20 |
| phrases8 | 28.61 | 37.34 | 28.75 | 0.99× | 1.30× | 6/20 | 20/20 |
| users8 | 9.65 | 23.19 | 9.47 | 1.01× | 2.51× | 13/20 | 20/20 |
| distinct-sparse | 6.09 | 7.14 | 5.87 | 1.03× | 1.22× | 11/20 | 18/20 |
| distinct-hot | 9.91 | 19.90 | 9.51 | 1.04× | 2.11× | 15/20 | 20/20 |
| distinct-wide | 14.19 | 27.16 | 13.32 | 1.03× | 1.85× | 11/20 | 19/20 |
| distinct-one | 24.08 | 30.91 | 25.01 | 0.99× | 1.24× | 9/20 | 18/20 |
| composite-wide | 27.99 | 20.16 | 28.59 | 1.01× | 0.73× | 12/20 | 0/20 |
| composite-hot | 6.48 | 8.15 | 6.80 | 0.94× | 1.21× | 8/20 | 17/20 |
| composite-one | 19.13 | 20.33 | 19.37 | 0.96× | 0.98× | 7/20 | 8/20 |
| composite-sparse | 5.58 | 6.34 | 5.87 | 1.03× | 1.11× | 11/20 | 13/20 |
| mix-both | 16.29 | 11.32 | 16.42 | 0.99× | 0.66× | 9/20 | 1/20 |
| mix-many | 17.62 | 12.78 | 18.21 | 1.00× | 0.65× | 8/20 | 0/20 |
| mix-long | 17.23 | 17.64 | 17.66 | 1.01× | 1.06× | 12/20 | 12/20 |
| mix-low | 15.46 | 10.91 | 15.60 | 1.00× | 0.67× | 10/20 | 0/20 |
| mix-dense | 11.73 | 6.35 | 11.98 | 0.99× | 0.53× | 7/20 | 0/20 |
| mix-high | 16.69 | 11.75 | 16.59 | 1.00× | 0.68× | 8/20 | 0/20 |
| report-Q11-8 | 9.24 | 13.02 | 9.03 | 1.01× | 1.42× | 10/20 | 20/20 |
| report-Q15-8 | 56.57 | 76.69 | 50.51 | 1.09× | 1.36× | 15/20 | 19/20 |
| report-Q14-8 | 46.87 | 83.71 | 48.49 | 1.05× | 1.75× | 12/20 | 19/20 |
| report-Q11-100 | 52.60 | 129.95 | 51.65 | 1.06× | 2.49× | 14/20 | 20/20 |
| report-Q15-100 | 417.21 | 667.65 | 376.16 | 1.10× | 1.62× | 15/20 | 19/20 |
| report-Q14-100 | 381.27 | 929.35 | 401.53 | 0.96× | 2.34× | 8/20 | 20/20 |

[share48-b](share48-b.csv)

