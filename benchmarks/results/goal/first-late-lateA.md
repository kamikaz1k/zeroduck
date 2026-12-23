### first-late versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 379.69 | 857.15 | 390.71 | 0.97× | 2.21× | 6/20 | 19/20 |
| report-Q11-100 | 52.22 | 117.79 | 50.25 | 0.99× | 2.25× | 8/20 | 18/20 |
| report-Q9-100 | 224.12 | 421.72 | 213.40 | 1.04× | 1.97× | 14/20 | 19/20 |
| report-Q14-8 | 45.39 | 75.82 | 44.26 | 1.03× | 1.72× | 16/20 | 20/20 |
| report-Q11-8 | 9.18 | 13.30 | 8.88 | 1.01× | 1.47× | 10/20 | 20/20 |
| report-Q9-8 | 25.79 | 33.82 | 25.77 | 1.00× | 1.30× | 10/20 | 20/20 |
| degree-single | 18.86 | 18.42 | 15.83 | 1.20× | 1.20× | 18/20 | 17/20 |
| degree-paired | 20.77 | 27.63 | 19.20 | 1.10× | 1.15× | 12/20 | 14/20 |
| degree-unique | 23.05 | 27.92 | 23.56 | 1.02× | 1.21× | 12/20 | 20/20 |
| degree-common | 12.07 | 16.51 | 12.47 | 0.96× | 1.36× | 7/20 | 20/20 |
| distinct-one | 24.00 | 28.12 | 22.45 | 1.06× | 1.24× | 14/20 | 19/20 |
| distinct-sparse | 5.59 | 6.32 | 5.59 | 1.01× | 1.14× | 12/20 | 17/20 |
| distinct-hot | 9.41 | 18.62 | 9.37 | 0.98× | 1.92× | 9/20 | 20/20 |
| distinct-wide | 9.08 | 17.48 | 8.85 | 0.97× | 1.96× | 9/20 | 20/20 |
| pairs-taxi | 170.35 | 95.04 | 167.57 | 1.02× | 0.57× | 11/20 | 0/20 |
| pairs-shuffled | 20.78 | 28.27 | 21.36 | 0.99× | 1.30× | 7/20 | 20/20 |
| mix-high | 16.39 | 12.40 | 17.01 | 0.99× | 0.66× | 10/20 | 1/20 |
| mix-low | 16.08 | 11.52 | 17.02 | 1.01× | 0.70× | 10/20 | 2/20 |
| report-Q15-8 | 48.37 | 58.84 | 48.12 | 1.00× | 1.21× | 9/20 | 19/20 |
| Q37 URL ranking | 26.35 | 55.15 | 26.19 | 0.99× | 2.11× | 7/20 | 20/20 |

[late48-a](late48-a.csv)

