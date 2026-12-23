### stream-runs versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 589.36 | 1408.78 | 542.42 | 1.00× | 2.27× | 13/24 | 24/24 |
| report-Q15-100 | 433.84 | 714.33 | 477.60 | 1.04× | 1.57× | 13/24 | 21/24 |
| Q6 distinct phrases | 309.26 | 497.76 | 305.55 | 0.97× | 1.53× | 9/24 | 19/24 |
| Q13 phrase ranking | 323.73 | 530.69 | 369.74 | 0.93× | 1.42× | 9/24 | 21/24 |
| report-Q11-100 | 58.56 | 148.98 | 61.13 | 0.96× | 2.43× | 11/24 | 24/24 |
| report-Q14-8 | 49.88 | 89.06 | 46.90 | 1.03× | 1.86× | 16/24 | 23/24 |
| report-Q15-8 | 52.08 | 66.63 | 52.49 | 1.03× | 1.28× | 17/24 | 22/24 |
| mix-high | 17.97 | 13.22 | 17.12 | 1.05× | 0.69× | 13/24 | 1/24 |
| mix-dense | 12.62 | 6.86 | 13.12 | 0.96× | 0.52× | 9/24 | 0/24 |
| mix-low | 19.19 | 12.44 | 17.41 | 1.02× | 0.69× | 13/24 | 0/24 |
| mix-long | 19.50 | 20.21 | 21.04 | 0.98× | 0.96× | 11/24 | 11/24 |
| mix-many | 19.13 | 13.37 | 18.69 | 1.01× | 0.71× | 16/24 | 1/24 |
| mix-both | 17.52 | 11.43 | 17.44 | 0.99× | 0.63× | 11/24 | 0/24 |
| composite-sparse | 6.28 | 7.02 | 6.38 | 0.99× | 1.09× | 11/24 | 17/24 |
| composite-one | 21.11 | 20.88 | 22.82 | 1.00× | 0.91× | 12/24 | 7/24 |
| composite-hot | 6.86 | 8.11 | 6.77 | 1.00× | 1.22× | 12/24 | 23/24 |
| composite-wide | 31.73 | 20.67 | 31.23 | 1.09× | 0.70× | 13/24 | 1/24 |
| distinct-one | 24.10 | 30.45 | 24.06 | 0.97× | 1.24× | 8/24 | 23/24 |
| distinct-wide | 10.95 | 21.56 | 12.94 | 0.91× | 1.76× | 7/24 | 24/24 |
| distinct-hot | 9.96 | 19.19 | 9.86 | 0.96× | 1.91× | 10/24 | 24/24 |
| distinct-sparse | 6.39 | 6.88 | 6.67 | 0.91× | 1.01× | 7/24 | 13/24 |
| self-many-exact | 36.22 | 48.68 | 38.64 | 1.00× | 1.27× | 13/24 | 22/24 |
| self-many-group | 55.41 | 48.10 | 53.66 | 1.02× | 0.91× | 13/24 | 8/24 |
| self-hot-group | 14.62 | 20.98 | 14.84 | 0.99× | 1.42× | 10/24 | 24/24 |
| self-spread-group | 15.05 | 20.67 | 14.71 | 1.00× | 1.39× | 12/24 | 24/24 |
| exact-URL-8 | 120.87 | 155.55 | 121.24 | 0.98× | 1.33× | 10/24 | 22/24 |
| exact-Title-8 | 146.20 | 227.12 | 155.45 | 0.95× | 1.40× | 10/24 | 19/24 |
| short-collisions-exact | 3.67 | 3.58 | 3.83 | 0.96× | 0.91× | 7/24 | 5/24 |

[stream48-a](stream48-a.csv) · [stream48-b](stream48-b.csv)

