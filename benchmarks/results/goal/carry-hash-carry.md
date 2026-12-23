### carry-hash versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 213.91 | 421.41 | 220.52 | 0.99× | 1.84× | 8/24 | 24/24 |
| report-Q11-100 | 50.50 | 118.30 | 50.23 | 0.99× | 2.27× | 8/24 | 24/24 |
| report-Q14-100 | 395.91 | 878.71 | 408.64 | 0.98× | 2.07× | 9/24 | 24/24 |
| report-Q9-8 | 26.61 | 33.34 | 26.81 | 1.02× | 1.24× | 14/24 | 22/24 |
| report-Q11-8 | 9.54 | 13.63 | 9.46 | 1.01× | 1.49× | 13/24 | 24/24 |
| report-Q14-8 | 44.28 | 77.55 | 44.91 | 0.99× | 1.68× | 7/24 | 24/24 |
| pairs-runs | 7.44 | 16.10 | 7.42 | 0.97× | 2.17× | 9/24 | 24/24 |
| pairs-shuffled | 21.17 | 29.25 | 21.13 | 0.98× | 1.36× | 8/24 | 24/24 |
| pairs-taxi | 167.83 | 98.25 | 175.72 | 0.98× | 0.55× | 10/24 | 0/24 |
| pairs-quantity | 551.18 | 486.25 | 560.04 | 0.96× | 0.86× | 7/24 | 3/24 |
| pairs-regions | 21.84 | 17.61 | 22.09 | 0.97× | 0.78× | 10/24 | 1/24 |
| pairs-engine | 21.51 | 39.04 | 21.24 | 1.01× | 1.75× | 13/24 | 23/24 |
| pairs-counter | 16.74 | 34.39 | 17.03 | 0.98× | 2.00× | 10/24 | 24/24 |
| pairs-refresh | 24.65 | 33.58 | 25.07 | 0.99× | 1.35× | 12/24 | 24/24 |
| distinct-wide | 8.89 | 17.52 | 11.07 | 0.84× | 1.60× | 8/24 | 23/24 |
| distinct-sparse | 5.76 | 6.09 | 5.79 | 1.01× | 1.06× | 14/24 | 19/24 |
| distinct-hot | 9.09 | 17.98 | 9.09 | 0.99× | 1.96× | 10/24 | 24/24 |
| users8 | 10.07 | 25.02 | 10.06 | 0.98× | 2.50× | 12/24 | 23/24 |
| distinct-one | 22.97 | 27.21 | 22.46 | 1.01× | 1.20× | 15/24 | 24/24 |
| report-Q15-8 | 48.13 | 57.67 | 48.20 | 0.99× | 1.19× | 11/24 | 24/24 |

[carry48-a](carry48-a.csv) · [carry48-b](carry48-b.csv)

