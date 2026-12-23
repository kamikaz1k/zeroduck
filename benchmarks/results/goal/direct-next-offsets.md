### direct-next versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 482.95 | 1113.09 | 418.27 | 1.13× | 2.62× | 29/40 | 39/40 |
| report-Q15-100 | 402.18 | 689.90 | 373.77 | 1.09× | 1.75× | 25/40 | 37/40 |
| Q6 distinct phrases | 257.08 | 447.84 | 249.50 | 1.04× | 1.71× | 23/40 | 39/40 |
| Q13 phrase ranking | 280.15 | 430.72 | 263.24 | 1.08× | 1.62× | 26/40 | 39/40 |
| report-Q11-100 | 54.26 | 135.86 | 55.54 | 0.99× | 2.48× | 18/40 | 38/40 |
| report-Q14-8 | 45.61 | 77.67 | 44.79 | 1.03× | 1.71× | 28/40 | 39/40 |
| report-Q15-8 | 49.41 | 61.23 | 47.36 | 1.04× | 1.27× | 28/40 | 37/40 |
| phrases8 | 29.11 | 38.99 | 29.27 | 0.99× | 1.30× | 15/40 | 38/40 |
| top8 | 33.11 | 42.44 | 33.12 | 1.00× | 1.26× | 20/40 | 38/40 |
| Q37 URL ranking | 27.72 | 60.64 | 27.62 | 0.99× | 2.10× | 18/40 | 40/40 |
| Q38 Title ranking | 12.98 | 34.64 | 12.94 | 1.01× | 2.62× | 23/40 | 39/40 |
| exact-URL-8 | 111.78 | 164.52 | 116.80 | 1.00× | 1.39× | 20/40 | 35/40 |
| exact-Title-8 | 138.17 | 191.61 | 138.48 | 0.98× | 1.42× | 18/40 | 38/40 |
| short-collisions-exact | 3.69 | 3.54 | 3.57 | 0.99× | 1.02× | 19/40 | 21/40 |
| mix-high | 16.54 | 12.28 | 17.67 | 0.99× | 0.69× | 19/40 | 1/40 |
| mix-low | 15.93 | 11.43 | 15.75 | 0.99× | 0.69× | 19/40 | 2/40 |
| mix-many | 18.65 | 12.47 | 18.88 | 0.99× | 0.63× | 18/40 | 0/40 |
| composite-one | 18.31 | 17.94 | 18.64 | 0.99× | 0.96× | 16/40 | 10/40 |
| composite-hot | 5.95 | 7.54 | 5.94 | 0.99× | 1.19× | 18/40 | 38/40 |
| composite-wide | 26.23 | 19.86 | 26.04 | 1.01× | 0.75× | 22/40 | 4/40 |
| distinct-one | 23.26 | 29.94 | 23.60 | 1.00× | 1.22× | 20/40 | 35/40 |
| distinct-wide | 11.81 | 19.03 | 10.67 | 1.04× | 1.84× | 23/40 | 39/40 |
| distinct-hot | 9.68 | 21.31 | 10.19 | 0.99× | 2.00× | 17/40 | 40/40 |
| distinct-sparse | 5.73 | 6.53 | 5.78 | 1.01× | 1.13× | 21/40 | 33/40 |
| self-many-exact | 28.75 | 37.87 | 30.10 | 0.96× | 1.26× | 15/40 | 39/40 |
| self-many-group | 46.70 | 42.50 | 45.97 | 0.98× | 0.90× | 17/40 | 8/40 |
| self-hot-group | 13.61 | 20.38 | 14.29 | 0.95× | 1.43× | 8/40 | 40/40 |
| self-spread-group | 14.11 | 21.70 | 14.42 | 0.93× | 1.46× | 9/40 | 38/40 |
| self-dict-group | 4.05 | 6.15 | 4.04 | 1.00× | 1.55× | 20/40 | 40/40 |
| large-4-exact | 51.23 | 39.96 | 54.49 | 0.99× | 0.75× | 18/40 | 2/40 |
| large-8-exact | 128.33 | 79.81 | 110.12 | 1.17× | 0.73× | 35/40 | 5/40 |
| large-17-group | 401.97 | 237.81 | 361.67 | 1.12× | 0.64× | 35/40 | 4/40 |
| large-27-exact | 861.75 | 379.40 | 810.26 | 1.04× | 0.44× | 24/40 | 3/40 |

[offsets48-a](offsets48-a.csv) · [offsets48-b](offsets48-b.csv)

