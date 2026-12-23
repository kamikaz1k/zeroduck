### share-groups versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 400.98 | 944.08 | 406.90 | 0.98× | 2.28× | 16/40 | 38/40 |
| report-Q15-100 | 396.47 | 686.02 | 378.50 | 1.02× | 1.74× | 23/40 | 38/40 |
| report-Q11-100 | 51.52 | 124.95 | 51.22 | 1.00× | 2.36× | 20/40 | 40/40 |
| report-Q14-8 | 47.20 | 82.46 | 44.29 | 1.11× | 1.87× | 32/40 | 39/40 |
| report-Q15-8 | 53.63 | 70.57 | 51.40 | 1.08× | 1.33× | 29/40 | 36/40 |
| report-Q11-8 | 9.23 | 12.90 | 9.19 | 1.00× | 1.42× | 20/40 | 40/40 |
| mix-high | 16.36 | 11.83 | 15.79 | 1.04× | 0.74× | 24/40 | 0/40 |
| mix-dense | 11.05 | 5.99 | 11.30 | 0.98× | 0.54× | 18/40 | 0/40 |
| mix-low | 15.54 | 11.99 | 16.43 | 1.00× | 0.68× | 20/40 | 1/40 |
| mix-long | 16.36 | 17.08 | 16.28 | 1.00× | 1.00× | 19/40 | 20/40 |
| mix-many | 17.53 | 12.44 | 17.16 | 0.99× | 0.66× | 17/40 | 0/40 |
| mix-both | 15.79 | 10.97 | 16.03 | 0.98× | 0.66× | 17/40 | 1/40 |
| composite-sparse | 5.43 | 6.12 | 5.40 | 1.01× | 1.12× | 22/40 | 36/40 |
| composite-one | 19.31 | 19.02 | 19.18 | 0.99× | 0.97× | 17/40 | 15/40 |
| composite-hot | 6.32 | 7.98 | 6.58 | 0.98× | 1.23× | 16/40 | 38/40 |
| composite-wide | 29.30 | 20.74 | 27.80 | 1.03× | 0.72× | 25/40 | 3/40 |
| distinct-one | 24.77 | 32.00 | 24.55 | 0.99× | 1.30× | 17/40 | 39/40 |
| distinct-wide | 11.59 | 21.35 | 11.93 | 1.03× | 1.94× | 21/40 | 40/40 |
| distinct-hot | 10.55 | 20.70 | 10.39 | 1.00× | 2.07× | 20/40 | 40/40 |
| distinct-sparse | 6.22 | 7.18 | 6.21 | 0.96× | 1.09× | 14/40 | 30/40 |
| users8 | 9.84 | 25.62 | 9.85 | 0.97× | 2.53× | 18/40 | 40/40 |
| phrases8 | 28.89 | 38.81 | 29.18 | 0.99× | 1.29× | 16/40 | 37/40 |
| top8 | 33.59 | 44.59 | 34.52 | 0.99× | 1.27× | 16/40 | 38/40 |

[share48-a](share48-a.csv) · [share48-b](share48-b.csv)

