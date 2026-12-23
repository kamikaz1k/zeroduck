### carry-plain versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 213.91 | 421.41 | 223.69 | 0.96× | 1.80× | 3/24 | 24/24 |
| report-Q11-100 | 50.50 | 118.30 | 49.93 | 1.00× | 2.37× | 13/24 | 24/24 |
| report-Q14-100 | 395.91 | 878.71 | 400.23 | 0.97× | 2.25× | 10/24 | 24/24 |
| report-Q9-8 | 26.61 | 33.34 | 26.78 | 1.00× | 1.25× | 12/24 | 22/24 |
| report-Q11-8 | 9.54 | 13.63 | 9.61 | 0.98× | 1.40× | 10/24 | 24/24 |
| report-Q14-8 | 44.28 | 77.55 | 46.10 | 0.97× | 1.68× | 4/24 | 24/24 |
| pairs-runs | 7.44 | 16.10 | 7.41 | 1.00× | 2.19× | 12/24 | 24/24 |
| pairs-shuffled | 21.17 | 29.25 | 21.76 | 0.96× | 1.34× | 5/24 | 24/24 |
| pairs-taxi | 167.83 | 98.25 | 178.12 | 0.96× | 0.55× | 9/24 | 1/24 |
| pairs-quantity | 551.18 | 486.25 | 572.38 | 0.97× | 0.84× | 8/24 | 4/24 |
| pairs-regions | 21.84 | 17.61 | 21.92 | 0.99× | 0.78× | 8/24 | 0/24 |
| pairs-engine | 21.51 | 39.04 | 22.34 | 0.97× | 1.71× | 6/24 | 23/24 |
| pairs-counter | 16.74 | 34.39 | 17.87 | 0.97× | 1.94× | 8/24 | 24/24 |
| pairs-refresh | 24.65 | 33.58 | 26.23 | 0.97× | 1.31× | 7/24 | 24/24 |
| distinct-wide | 8.89 | 17.52 | 10.48 | 0.98× | 1.70× | 10/24 | 24/24 |
| distinct-sparse | 5.76 | 6.09 | 5.52 | 1.03× | 1.11× | 18/24 | 21/24 |
| distinct-hot | 9.09 | 17.98 | 9.59 | 0.97× | 1.92× | 8/24 | 24/24 |
| users8 | 10.07 | 25.02 | 10.02 | 1.03× | 2.44× | 15/24 | 24/24 |
| distinct-one | 22.97 | 27.21 | 22.91 | 0.97× | 1.17× | 8/24 | 22/24 |
| report-Q15-8 | 48.13 | 57.67 | 47.98 | 1.01× | 1.20× | 14/24 | 24/24 |

[carry48-a](carry48-a.csv) · [carry48-b](carry48-b.csv)

