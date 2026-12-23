### stream-direct versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 482.95 | 1113.09 | 447.28 | 1.06× | 2.59× | 24/40 | 40/40 |
| report-Q15-100 | 402.18 | 689.90 | 401.37 | 1.04× | 1.68× | 23/40 | 39/40 |
| Q6 distinct phrases | 257.08 | 447.84 | 274.33 | 0.97× | 1.62× | 17/40 | 39/40 |
| Q13 phrase ranking | 280.15 | 430.72 | 269.33 | 1.06× | 1.57× | 25/40 | 36/40 |
| report-Q11-100 | 54.26 | 135.86 | 58.78 | 0.98× | 2.34× | 17/40 | 39/40 |
| report-Q14-8 | 45.61 | 77.67 | 43.92 | 1.04× | 1.75× | 33/40 | 39/40 |
| report-Q15-8 | 49.41 | 61.23 | 47.36 | 1.03× | 1.28× | 29/40 | 37/40 |
| phrases8 | 29.11 | 38.99 | 29.07 | 1.00× | 1.32× | 16/40 | 40/40 |
| top8 | 33.11 | 42.44 | 33.53 | 1.01× | 1.26× | 21/40 | 39/40 |
| Q37 URL ranking | 27.72 | 60.64 | 27.75 | 1.00× | 2.12× | 21/40 | 40/40 |
| Q38 Title ranking | 12.98 | 34.64 | 13.16 | 1.00× | 2.63× | 21/40 | 40/40 |
| exact-URL-8 | 111.78 | 164.52 | 118.50 | 0.96× | 1.34× | 17/40 | 35/40 |
| exact-Title-8 | 138.17 | 191.61 | 136.60 | 0.99× | 1.42× | 18/40 | 36/40 |
| short-collisions-exact | 3.69 | 3.54 | 3.61 | 0.98× | 1.03× | 18/40 | 22/40 |
| mix-high | 16.54 | 12.28 | 18.64 | 0.97× | 0.66× | 17/40 | 2/40 |
| mix-low | 15.93 | 11.43 | 15.70 | 1.00× | 0.71× | 20/40 | 1/40 |
| mix-many | 18.65 | 12.47 | 18.45 | 1.01× | 0.64× | 23/40 | 0/40 |
| composite-one | 18.31 | 17.94 | 18.47 | 1.00× | 0.96× | 19/40 | 9/40 |
| composite-hot | 5.95 | 7.54 | 5.98 | 1.00× | 1.23× | 20/40 | 37/40 |
| composite-wide | 26.23 | 19.86 | 26.98 | 0.98× | 0.72× | 17/40 | 2/40 |
| distinct-one | 23.26 | 29.94 | 23.67 | 1.00× | 1.27× | 22/40 | 39/40 |
| distinct-wide | 11.81 | 19.03 | 11.43 | 0.94× | 1.72× | 17/40 | 40/40 |
| distinct-hot | 9.68 | 21.31 | 9.96 | 0.99× | 2.04× | 19/40 | 40/40 |
| distinct-sparse | 5.73 | 6.53 | 5.95 | 0.95× | 1.07× | 14/40 | 31/40 |
| self-many-exact | 28.75 | 37.87 | 28.67 | 0.99× | 1.30× | 18/40 | 35/40 |
| self-many-group | 46.70 | 42.50 | 47.93 | 1.00× | 0.91× | 19/40 | 5/40 |
| self-hot-group | 13.61 | 20.38 | 14.00 | 0.99× | 1.50× | 19/40 | 40/40 |
| self-spread-group | 14.11 | 21.70 | 14.05 | 0.98× | 1.60× | 17/40 | 39/40 |
| self-dict-group | 4.05 | 6.15 | 4.00 | 1.01× | 1.58× | 21/40 | 39/40 |
| large-4-exact | 51.23 | 39.96 | 52.25 | 1.01× | 0.77× | 21/40 | 2/40 |
| large-8-exact | 128.33 | 79.81 | 131.00 | 0.99× | 0.61× | 18/40 | 0/40 |
| large-17-group | 401.97 | 237.81 | 400.98 | 1.03× | 0.58× | 22/40 | 0/40 |
| large-27-exact | 861.75 | 379.40 | 890.85 | 0.96× | 0.40× | 17/40 | 1/40 |

[offsets48-a](offsets48-a.csv) · [offsets48-b](offsets48-b.csv)

