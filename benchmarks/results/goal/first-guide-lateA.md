### first-guide versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 379.69 | 857.15 | 391.94 | 1.02× | 2.19× | 11/20 | 20/20 |
| report-Q11-100 | 52.22 | 117.79 | 52.05 | 0.99× | 2.25× | 7/20 | 20/20 |
| report-Q9-100 | 224.12 | 421.72 | 226.95 | 1.03× | 1.86× | 11/20 | 20/20 |
| report-Q14-8 | 45.39 | 75.82 | 44.35 | 1.04× | 1.71× | 15/20 | 20/20 |
| report-Q11-8 | 9.18 | 13.30 | 9.15 | 0.97× | 1.45× | 9/20 | 20/20 |
| report-Q9-8 | 25.79 | 33.82 | 25.71 | 1.01× | 1.33× | 10/20 | 20/20 |
| degree-single | 18.86 | 18.42 | 17.19 | 1.10× | 1.14× | 15/20 | 16/20 |
| degree-paired | 20.77 | 27.63 | 20.26 | 1.02× | 1.10× | 12/20 | 13/20 |
| degree-unique | 23.05 | 27.92 | 23.66 | 0.98× | 1.23× | 9/20 | 20/20 |
| degree-common | 12.07 | 16.51 | 12.60 | 0.99× | 1.39× | 10/20 | 19/20 |
| distinct-one | 24.00 | 28.12 | 22.58 | 1.05× | 1.26× | 16/20 | 19/20 |
| distinct-sparse | 5.59 | 6.32 | 5.72 | 0.99× | 1.11× | 9/20 | 16/20 |
| distinct-hot | 9.41 | 18.62 | 9.28 | 1.00× | 1.98× | 10/20 | 20/20 |
| distinct-wide | 9.08 | 17.48 | 10.58 | 0.99× | 1.74× | 7/20 | 20/20 |
| pairs-taxi | 170.35 | 95.04 | 170.51 | 0.98× | 0.57× | 9/20 | 0/20 |
| pairs-shuffled | 20.78 | 28.27 | 21.28 | 0.98× | 1.30× | 8/20 | 19/20 |
| mix-high | 16.39 | 12.40 | 17.26 | 0.97× | 0.76× | 7/20 | 1/20 |
| mix-low | 16.08 | 11.52 | 15.70 | 1.01× | 0.70× | 11/20 | 1/20 |
| report-Q15-8 | 48.37 | 58.84 | 47.85 | 1.01× | 1.22× | 14/20 | 20/20 |
| Q37 URL ranking | 26.35 | 55.15 | 26.02 | 0.99× | 2.13× | 9/20 | 20/20 |

[late48-a](late48-a.csv)

