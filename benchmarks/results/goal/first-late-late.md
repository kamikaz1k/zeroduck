### first-late versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 429.08 | 1268.53 | 464.55 | 0.94× | 2.45× | 14/40 | 39/40 |
| report-Q11-100 | 51.90 | 118.06 | 50.51 | 1.00× | 2.26× | 17/40 | 38/40 |
| report-Q9-100 | 239.08 | 441.42 | 243.30 | 1.03× | 1.94× | 23/40 | 38/40 |
| report-Q14-8 | 46.76 | 79.86 | 45.61 | 1.04× | 1.74× | 31/40 | 40/40 |
| report-Q11-8 | 9.25 | 13.30 | 9.34 | 0.98× | 1.40× | 15/40 | 39/40 |
| report-Q9-8 | 26.25 | 34.60 | 27.03 | 1.00× | 1.30× | 20/40 | 40/40 |
| degree-single | 18.40 | 17.69 | 16.03 | 1.15× | 1.13× | 36/40 | 33/40 |
| degree-paired | 20.21 | 23.79 | 19.55 | 1.00× | 1.13× | 20/40 | 27/40 |
| degree-unique | 23.17 | 28.26 | 23.69 | 0.98× | 1.17× | 18/40 | 38/40 |
| degree-common | 12.51 | 16.77 | 12.68 | 0.96× | 1.35× | 17/40 | 40/40 |
| distinct-one | 23.55 | 28.42 | 23.03 | 1.02× | 1.24× | 25/40 | 37/40 |
| distinct-sparse | 5.85 | 6.52 | 5.87 | 0.99× | 1.14× | 20/40 | 30/40 |
| distinct-hot | 9.40 | 18.89 | 9.66 | 0.97× | 1.92× | 16/40 | 40/40 |
| distinct-wide | 10.33 | 18.10 | 11.30 | 0.96× | 1.84× | 17/40 | 38/40 |
| pairs-taxi | 173.94 | 99.14 | 170.07 | 1.02× | 0.59× | 23/40 | 0/40 |
| pairs-shuffled | 23.68 | 32.32 | 23.41 | 1.00× | 1.36× | 22/40 | 38/40 |
| mix-high | 16.50 | 12.39 | 17.78 | 1.02× | 0.68× | 22/40 | 3/40 |
| mix-low | 16.47 | 11.52 | 16.65 | 1.01× | 0.70× | 21/40 | 3/40 |
| report-Q15-8 | 49.83 | 67.89 | 50.42 | 1.00× | 1.24× | 21/40 | 37/40 |
| Q37 URL ranking | 26.15 | 55.21 | 26.11 | 1.00× | 2.12× | 18/40 | 40/40 |

[late48-a](late48-a.csv) · [late48-b](late48-b.csv)

