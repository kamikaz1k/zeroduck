### share-soon versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 400.98 | 944.08 | 415.40 | 0.97× | 2.22× | 15/40 | 40/40 |
| report-Q15-100 | 396.47 | 686.02 | 386.58 | 1.00× | 1.55× | 20/40 | 39/40 |
| report-Q11-100 | 51.52 | 124.95 | 52.28 | 0.99× | 2.31× | 16/40 | 39/40 |
| report-Q14-8 | 47.20 | 82.46 | 44.86 | 1.09× | 1.86× | 32/40 | 40/40 |
| report-Q15-8 | 53.63 | 70.57 | 49.31 | 1.09× | 1.37× | 28/40 | 37/40 |
| report-Q11-8 | 9.23 | 12.90 | 9.13 | 1.00× | 1.40× | 20/40 | 40/40 |
| mix-high | 16.36 | 11.83 | 16.21 | 1.00× | 0.72× | 19/40 | 1/40 |
| mix-dense | 11.05 | 5.99 | 11.02 | 0.99× | 0.54× | 19/40 | 0/40 |
| mix-low | 15.54 | 11.99 | 16.36 | 1.00× | 0.69× | 22/40 | 0/40 |
| mix-long | 16.36 | 17.08 | 16.78 | 1.00× | 0.96× | 18/40 | 17/40 |
| mix-many | 17.53 | 12.44 | 17.24 | 1.00× | 0.66× | 17/40 | 0/40 |
| mix-both | 15.79 | 10.97 | 15.89 | 1.00× | 0.65× | 21/40 | 0/40 |
| composite-sparse | 5.43 | 6.12 | 5.41 | 1.02× | 1.12× | 22/40 | 35/40 |
| composite-one | 19.31 | 19.02 | 19.12 | 1.01× | 0.98× | 24/40 | 18/40 |
| composite-hot | 6.32 | 7.98 | 6.67 | 0.99× | 1.24× | 19/40 | 37/40 |
| composite-wide | 29.30 | 20.74 | 29.20 | 0.98× | 0.69× | 19/40 | 1/40 |
| distinct-one | 24.77 | 32.00 | 24.43 | 1.01× | 1.26× | 23/40 | 36/40 |
| distinct-wide | 11.59 | 21.35 | 12.08 | 0.94× | 1.85× | 16/40 | 40/40 |
| distinct-hot | 10.55 | 20.70 | 9.88 | 1.03× | 2.03× | 21/40 | 39/40 |
| distinct-sparse | 6.22 | 7.18 | 6.46 | 0.96× | 1.08× | 12/40 | 28/40 |
| users8 | 9.84 | 25.62 | 9.87 | 0.99× | 2.49× | 19/40 | 40/40 |
| phrases8 | 28.89 | 38.81 | 29.37 | 0.98× | 1.30× | 12/40 | 37/40 |
| top8 | 33.59 | 44.59 | 34.20 | 1.00× | 1.29× | 17/40 | 39/40 |

[share48-a](share48-a.csv) · [share48-b](share48-b.csv)

