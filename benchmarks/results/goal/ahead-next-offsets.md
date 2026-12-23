### ahead-next versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 482.95 | 1113.09 | 469.00 | 1.06× | 2.43× | 24/40 | 38/40 |
| report-Q15-100 | 402.18 | 689.90 | 418.90 | 1.03× | 1.65× | 22/40 | 38/40 |
| Q6 distinct phrases | 257.08 | 447.84 | 241.34 | 1.08× | 1.75× | 29/40 | 36/40 |
| Q13 phrase ranking | 280.15 | 430.72 | 256.12 | 1.07× | 1.64× | 27/40 | 38/40 |
| report-Q11-100 | 54.26 | 135.86 | 55.36 | 0.99× | 2.33× | 19/40 | 39/40 |
| report-Q14-8 | 45.61 | 77.67 | 46.48 | 0.99× | 1.67× | 18/40 | 40/40 |
| report-Q15-8 | 49.41 | 61.23 | 49.31 | 1.01× | 1.23× | 23/40 | 39/40 |
| phrases8 | 29.11 | 38.99 | 29.03 | 0.98× | 1.34× | 16/40 | 39/40 |
| top8 | 33.11 | 42.44 | 33.71 | 1.00× | 1.26× | 20/40 | 38/40 |
| Q37 URL ranking | 27.72 | 60.64 | 27.00 | 1.01× | 2.15× | 24/40 | 40/40 |
| Q38 Title ranking | 12.98 | 34.64 | 12.98 | 1.01× | 2.63× | 22/40 | 39/40 |
| exact-URL-8 | 111.78 | 164.52 | 118.58 | 0.99× | 1.35× | 15/40 | 36/40 |
| exact-Title-8 | 138.17 | 191.61 | 129.72 | 0.98× | 1.39× | 18/40 | 34/40 |
| short-collisions-exact | 3.69 | 3.54 | 3.38 | 1.00× | 1.07× | 20/40 | 22/40 |
| mix-high | 16.54 | 12.28 | 17.51 | 0.97× | 0.66× | 14/40 | 2/40 |
| mix-low | 15.93 | 11.43 | 15.70 | 1.00× | 0.70× | 21/40 | 3/40 |
| mix-many | 18.65 | 12.47 | 17.86 | 1.02× | 0.67× | 23/40 | 1/40 |
| composite-one | 18.31 | 17.94 | 18.57 | 1.00× | 0.94× | 18/40 | 7/40 |
| composite-hot | 5.95 | 7.54 | 6.00 | 1.03× | 1.22× | 22/40 | 38/40 |
| composite-wide | 26.23 | 19.86 | 27.34 | 0.95× | 0.71× | 17/40 | 3/40 |
| distinct-one | 23.26 | 29.94 | 24.07 | 0.99× | 1.24× | 14/40 | 37/40 |
| distinct-wide | 11.81 | 19.03 | 10.75 | 1.07× | 1.85× | 25/40 | 40/40 |
| distinct-hot | 9.68 | 21.31 | 9.95 | 1.02× | 2.04× | 21/40 | 40/40 |
| distinct-sparse | 5.73 | 6.53 | 5.77 | 0.99× | 1.11× | 15/40 | 36/40 |
| self-many-exact | 28.75 | 37.87 | 29.62 | 0.96× | 1.28× | 9/40 | 37/40 |
| self-many-group | 46.70 | 42.50 | 49.02 | 0.99× | 0.90× | 18/40 | 5/40 |
| self-hot-group | 13.61 | 20.38 | 14.15 | 0.95× | 1.43× | 10/40 | 40/40 |
| self-spread-group | 14.11 | 21.70 | 13.97 | 0.97× | 1.54× | 16/40 | 40/40 |
| self-dict-group | 4.05 | 6.15 | 4.08 | 1.00× | 1.55× | 20/40 | 40/40 |
| large-4-exact | 51.23 | 39.96 | 51.93 | 0.98× | 0.77× | 18/40 | 3/40 |
| large-8-exact | 128.33 | 79.81 | 112.85 | 1.16× | 0.70× | 38/40 | 5/40 |
| large-17-group | 401.97 | 237.81 | 335.04 | 1.22× | 0.69× | 33/40 | 2/40 |
| large-27-exact | 861.75 | 379.40 | 816.27 | 1.03× | 0.43× | 23/40 | 2/40 |

[offsets48-a](offsets48-a.csv) · [offsets48-b](offsets48-b.csv)

