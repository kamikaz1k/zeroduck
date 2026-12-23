### share-groups versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| top8 | 32.96 | 42.55 | 33.77 | 0.99× | 1.26× | 7/20 | 19/20 |
| phrases8 | 28.61 | 37.34 | 28.95 | 0.99× | 1.27× | 7/20 | 19/20 |
| users8 | 9.65 | 23.19 | 9.34 | 1.00× | 2.49× | 11/20 | 20/20 |
| distinct-sparse | 6.09 | 7.14 | 6.14 | 0.97× | 1.15× | 8/20 | 16/20 |
| distinct-hot | 9.91 | 19.90 | 9.98 | 1.00× | 2.01× | 10/20 | 20/20 |
| distinct-wide | 14.19 | 27.16 | 11.35 | 1.03× | 2.15× | 11/20 | 20/20 |
| distinct-one | 24.08 | 30.91 | 24.50 | 1.02× | 1.29× | 11/20 | 19/20 |
| composite-wide | 27.99 | 20.16 | 27.04 | 1.03× | 0.72× | 13/20 | 0/20 |
| composite-hot | 6.48 | 8.15 | 6.84 | 0.98× | 1.25× | 9/20 | 18/20 |
| composite-one | 19.13 | 20.33 | 18.71 | 1.00× | 1.00× | 10/20 | 9/20 |
| composite-sparse | 5.58 | 6.34 | 5.47 | 1.04× | 1.15× | 14/20 | 16/20 |
| mix-both | 16.29 | 11.32 | 16.07 | 1.00× | 0.66× | 10/20 | 0/20 |
| mix-many | 17.62 | 12.78 | 17.76 | 0.99× | 0.66× | 8/20 | 0/20 |
| mix-long | 17.23 | 17.64 | 16.63 | 0.99× | 1.03× | 9/20 | 11/20 |
| mix-low | 15.46 | 10.91 | 16.34 | 1.00× | 0.65× | 10/20 | 0/20 |
| mix-dense | 11.73 | 6.35 | 12.05 | 0.98× | 0.53× | 9/20 | 0/20 |
| mix-high | 16.69 | 11.75 | 16.03 | 1.04× | 0.74× | 12/20 | 0/20 |
| report-Q11-8 | 9.24 | 13.02 | 9.19 | 1.00× | 1.42× | 10/20 | 20/20 |
| report-Q15-8 | 56.57 | 76.69 | 51.40 | 1.08× | 1.41× | 14/20 | 18/20 |
| report-Q14-8 | 46.87 | 83.71 | 44.82 | 1.10× | 1.87× | 16/20 | 20/20 |
| report-Q11-100 | 52.60 | 129.95 | 52.69 | 0.99× | 2.34× | 10/20 | 20/20 |
| report-Q15-100 | 417.21 | 667.65 | 416.29 | 1.00× | 1.60× | 10/20 | 18/20 |
| report-Q14-100 | 381.27 | 929.35 | 404.92 | 0.97× | 2.24× | 8/20 | 19/20 |

[share48-b](share48-b.csv)

