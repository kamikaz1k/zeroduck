### carry-hash versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 234.96 | 444.71 | 239.21 | 0.98× | 1.91× | 5/12 | 12/12 |
| report-Q11-100 | 53.77 | 131.42 | 54.27 | 0.97× | 2.36× | 3/12 | 12/12 |
| report-Q14-100 | 399.61 | 860.95 | 394.14 | 1.01× | 2.11× | 6/12 | 12/12 |
| report-Q9-8 | 30.22 | 34.99 | 29.48 | 1.02× | 1.25× | 7/12 | 10/12 |
| report-Q11-8 | 9.68 | 13.79 | 9.76 | 1.04× | 1.50× | 8/12 | 12/12 |
| report-Q14-8 | 42.95 | 77.55 | 44.54 | 0.99× | 1.75× | 4/12 | 12/12 |
| pairs-runs | 7.71 | 17.67 | 8.06 | 0.94× | 2.18× | 4/12 | 12/12 |
| pairs-shuffled | 21.06 | 29.92 | 21.00 | 0.98× | 1.42× | 3/12 | 12/12 |
| pairs-taxi | 175.72 | 100.83 | 180.02 | 1.00× | 0.57× | 7/12 | 0/12 |
| pairs-quantity | 538.68 | 486.25 | 560.04 | 0.96× | 0.84× | 4/12 | 1/12 |
| pairs-regions | 20.80 | 16.30 | 21.43 | 0.97× | 0.78× | 4/12 | 0/12 |
| pairs-engine | 21.38 | 37.73 | 21.46 | 0.97× | 1.70× | 4/12 | 12/12 |
| pairs-counter | 16.01 | 31.12 | 16.18 | 0.97× | 1.94× | 5/12 | 12/12 |
| pairs-refresh | 24.55 | 33.19 | 25.30 | 0.98× | 1.35× | 4/12 | 12/12 |
| distinct-wide | 8.89 | 17.52 | 12.04 | 0.85× | 1.58× | 3/12 | 12/12 |
| distinct-sparse | 5.76 | 6.20 | 5.66 | 1.02× | 1.09× | 7/12 | 10/12 |
| distinct-hot | 9.88 | 20.67 | 10.18 | 0.98× | 1.92× | 3/12 | 12/12 |
| users8 | 9.97 | 25.56 | 10.84 | 0.91× | 2.37× | 3/12 | 11/12 |
| distinct-one | 22.91 | 26.45 | 22.40 | 1.01× | 1.21× | 7/12 | 12/12 |
| report-Q15-8 | 47.76 | 57.55 | 48.59 | 0.98× | 1.17× | 4/12 | 12/12 |

[carry48-a](carry48-a.csv)

