### share-one versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 400.98 | 944.08 | 423.10 | 0.98× | 2.28× | 18/40 | 40/40 |
| report-Q15-100 | 396.47 | 686.02 | 378.31 | 1.04× | 1.64× | 27/40 | 38/40 |
| report-Q11-100 | 51.52 | 124.95 | 51.62 | 1.01× | 2.38× | 21/40 | 40/40 |
| report-Q14-8 | 47.20 | 82.46 | 47.41 | 1.06× | 1.79× | 25/40 | 38/40 |
| report-Q15-8 | 53.63 | 70.57 | 51.00 | 1.11× | 1.32× | 28/40 | 37/40 |
| report-Q11-8 | 9.23 | 12.90 | 9.18 | 1.00× | 1.39× | 20/40 | 40/40 |
| mix-high | 16.36 | 11.83 | 16.06 | 1.00× | 0.72× | 19/40 | 0/40 |
| mix-dense | 11.05 | 5.99 | 10.93 | 1.00× | 0.54× | 20/40 | 0/40 |
| mix-low | 15.54 | 11.99 | 15.60 | 1.01× | 0.70× | 21/40 | 0/40 |
| mix-long | 16.36 | 17.08 | 16.55 | 1.01× | 1.03× | 22/40 | 21/40 |
| mix-many | 17.53 | 12.44 | 18.06 | 0.99× | 0.66× | 17/40 | 0/40 |
| mix-both | 15.79 | 10.97 | 15.91 | 1.00× | 0.66× | 19/40 | 1/40 |
| composite-sparse | 5.43 | 6.12 | 5.58 | 0.98× | 1.11× | 18/40 | 30/40 |
| composite-one | 19.31 | 19.02 | 19.60 | 0.98× | 0.95× | 15/40 | 13/40 |
| composite-hot | 6.32 | 7.98 | 6.41 | 0.98× | 1.25× | 18/40 | 35/40 |
| composite-wide | 29.30 | 20.74 | 28.84 | 1.02× | 0.74× | 23/40 | 4/40 |
| distinct-one | 24.77 | 32.00 | 25.08 | 0.98× | 1.22× | 14/40 | 35/40 |
| distinct-wide | 11.59 | 21.35 | 13.14 | 0.97× | 1.65× | 19/40 | 38/40 |
| distinct-hot | 10.55 | 20.70 | 10.22 | 1.02× | 2.07× | 23/40 | 39/40 |
| distinct-sparse | 6.22 | 7.18 | 6.19 | 1.04× | 1.13× | 22/40 | 33/40 |
| users8 | 9.84 | 25.62 | 9.81 | 1.00× | 2.57× | 22/40 | 40/40 |
| phrases8 | 28.89 | 38.81 | 29.11 | 0.99× | 1.26× | 11/40 | 37/40 |
| top8 | 33.59 | 44.59 | 33.66 | 1.00× | 1.33× | 22/40 | 39/40 |

[share48-a](share48-a.csv) · [share48-b](share48-b.csv)

