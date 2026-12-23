### first-guide versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 429.08 | 1268.53 | 452.17 | 1.00× | 2.30× | 20/40 | 38/40 |
| report-Q11-100 | 51.90 | 118.06 | 51.54 | 0.99× | 2.27× | 16/40 | 40/40 |
| report-Q9-100 | 239.08 | 441.42 | 235.45 | 1.06× | 1.99× | 25/40 | 40/40 |
| report-Q14-8 | 46.76 | 79.86 | 44.50 | 1.04× | 1.75× | 28/40 | 40/40 |
| report-Q11-8 | 9.25 | 13.30 | 9.22 | 0.98× | 1.45× | 18/40 | 39/40 |
| report-Q9-8 | 26.25 | 34.60 | 26.05 | 1.00× | 1.35× | 20/40 | 39/40 |
| degree-single | 18.40 | 17.69 | 16.52 | 1.13× | 1.10× | 33/40 | 32/40 |
| degree-paired | 20.21 | 23.79 | 19.35 | 1.04× | 1.13× | 24/40 | 30/40 |
| degree-unique | 23.17 | 28.26 | 23.81 | 0.96× | 1.22× | 18/40 | 39/40 |
| degree-common | 12.51 | 16.77 | 12.86 | 0.95× | 1.34× | 17/40 | 39/40 |
| distinct-one | 23.55 | 28.42 | 22.34 | 1.04× | 1.29× | 30/40 | 39/40 |
| distinct-sparse | 5.85 | 6.52 | 5.96 | 0.97× | 1.10× | 16/40 | 30/40 |
| distinct-hot | 9.40 | 18.89 | 9.43 | 1.00× | 1.96× | 21/40 | 40/40 |
| distinct-wide | 10.33 | 18.10 | 11.38 | 0.99× | 1.84× | 18/40 | 40/40 |
| pairs-taxi | 173.94 | 99.14 | 174.36 | 0.98× | 0.56× | 15/40 | 0/40 |
| pairs-shuffled | 23.68 | 32.32 | 24.14 | 1.01× | 1.33× | 22/40 | 35/40 |
| mix-high | 16.50 | 12.39 | 16.79 | 1.00× | 0.75× | 19/40 | 4/40 |
| mix-low | 16.47 | 11.52 | 16.12 | 0.99× | 0.69× | 19/40 | 1/40 |
| report-Q15-8 | 49.83 | 67.89 | 50.37 | 1.01× | 1.24× | 25/40 | 35/40 |
| Q37 URL ranking | 26.15 | 55.21 | 26.05 | 1.00× | 2.12× | 21/40 | 40/40 |

[late48-a](late48-a.csv) · [late48-b](late48-b.csv)

