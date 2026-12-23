### share-soon versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| top8 | 32.96 | 42.55 | 33.03 | 1.00× | 1.29× | 12/20 | 20/20 |
| phrases8 | 28.61 | 37.34 | 28.73 | 0.99× | 1.27× | 6/20 | 20/20 |
| users8 | 9.65 | 23.19 | 9.79 | 0.99× | 2.42× | 9/20 | 20/20 |
| distinct-sparse | 6.09 | 7.14 | 6.31 | 0.96× | 1.09× | 5/20 | 15/20 |
| distinct-hot | 9.91 | 19.90 | 9.37 | 1.05× | 2.13× | 13/20 | 20/20 |
| distinct-wide | 14.19 | 27.16 | 12.71 | 0.91× | 2.05× | 8/20 | 20/20 |
| distinct-one | 24.08 | 30.91 | 23.45 | 1.01× | 1.26× | 13/20 | 18/20 |
| composite-wide | 27.99 | 20.16 | 27.60 | 1.04× | 0.72× | 11/20 | 0/20 |
| composite-hot | 6.48 | 8.15 | 7.05 | 1.00× | 1.20× | 10/20 | 18/20 |
| composite-one | 19.13 | 20.33 | 18.96 | 1.00× | 1.02× | 11/20 | 13/20 |
| composite-sparse | 5.58 | 6.34 | 5.56 | 1.02× | 1.15× | 11/20 | 17/20 |
| mix-both | 16.29 | 11.32 | 16.28 | 1.01× | 0.65× | 11/20 | 0/20 |
| mix-many | 17.62 | 12.78 | 17.29 | 0.97× | 0.65× | 8/20 | 0/20 |
| mix-long | 17.23 | 17.64 | 17.27 | 1.00× | 1.01× | 10/20 | 10/20 |
| mix-low | 15.46 | 10.91 | 15.78 | 1.00× | 0.68× | 12/20 | 0/20 |
| mix-dense | 11.73 | 6.35 | 11.76 | 1.02× | 0.53× | 11/20 | 0/20 |
| mix-high | 16.69 | 11.75 | 16.44 | 0.99× | 0.72× | 8/20 | 0/20 |
| report-Q11-8 | 9.24 | 13.02 | 9.13 | 1.03× | 1.45× | 11/20 | 20/20 |
| report-Q15-8 | 56.57 | 76.69 | 49.84 | 1.04× | 1.42× | 13/20 | 18/20 |
| report-Q14-8 | 46.87 | 83.71 | 47.23 | 1.06× | 1.82× | 14/20 | 20/20 |
| report-Q11-100 | 52.60 | 129.95 | 53.02 | 0.99× | 2.35× | 8/20 | 20/20 |
| report-Q15-100 | 417.21 | 667.65 | 392.80 | 0.97× | 1.52× | 9/20 | 20/20 |
| report-Q14-100 | 381.27 | 929.35 | 397.99 | 0.98× | 2.23× | 6/20 | 20/20 |

[share48-b](share48-b.csv)

