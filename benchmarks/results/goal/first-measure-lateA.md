### first-measure versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 379.69 | 857.15 | 405.50 | 0.98× | 2.15× | 6/20 | 19/20 |
| report-Q11-100 | 52.22 | 117.79 | 53.08 | 0.98× | 2.21× | 7/20 | 19/20 |
| report-Q9-100 | 224.12 | 421.72 | 214.21 | 1.01× | 1.90× | 13/20 | 20/20 |
| report-Q14-8 | 45.39 | 75.82 | 44.70 | 1.02× | 1.69× | 12/20 | 20/20 |
| report-Q11-8 | 9.18 | 13.30 | 9.28 | 0.99× | 1.42× | 8/20 | 20/20 |
| report-Q9-8 | 25.79 | 33.82 | 25.35 | 1.00× | 1.30× | 9/20 | 20/20 |
| degree-single | 18.86 | 18.42 | 14.86 | 1.26× | 1.21× | 20/20 | 19/20 |
| degree-paired | 20.77 | 27.63 | 22.33 | 0.96× | 1.14× | 10/20 | 12/20 |
| degree-unique | 23.05 | 27.92 | 23.16 | 1.02× | 1.24× | 12/20 | 20/20 |
| degree-common | 12.07 | 16.51 | 12.09 | 1.04× | 1.46× | 14/20 | 20/20 |
| distinct-one | 24.00 | 28.12 | 22.06 | 1.05× | 1.24× | 17/20 | 20/20 |
| distinct-sparse | 5.59 | 6.32 | 5.72 | 0.97× | 1.11× | 8/20 | 18/20 |
| distinct-hot | 9.41 | 18.62 | 9.39 | 1.02× | 1.95× | 11/20 | 20/20 |
| distinct-wide | 9.08 | 17.48 | 10.71 | 0.87× | 1.64× | 6/20 | 20/20 |
| pairs-taxi | 170.35 | 95.04 | 167.08 | 1.00× | 0.57× | 10/20 | 0/20 |
| pairs-shuffled | 20.78 | 28.27 | 21.15 | 0.99× | 1.30× | 4/20 | 20/20 |
| mix-high | 16.39 | 12.40 | 17.59 | 0.99× | 0.69× | 9/20 | 2/20 |
| mix-low | 16.08 | 11.52 | 15.74 | 1.00× | 0.72× | 10/20 | 2/20 |
| report-Q15-8 | 48.37 | 58.84 | 47.95 | 1.01× | 1.22× | 12/20 | 20/20 |
| Q37 URL ranking | 26.35 | 55.15 | 26.24 | 0.98× | 2.11× | 8/20 | 20/20 |

[late48-a](late48-a.csv)

