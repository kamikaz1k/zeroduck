### grow-seven versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-8-exact | 137.23 | 80.46 | 125.67 | 1.04× | 0.64× | 16/24 | 2/24 |
| large-17-group | 401.36 | 261.83 | 316.35 | 1.22× | 0.74× | 18/24 | 2/24 |
| large-24-exact | 699.39 | 456.78 | 652.29 | 1.11× | 0.67× | 16/24 | 3/24 |
| Q6 distinct phrases | 244.67 | 402.56 | 242.19 | 0.97× | 1.68× | 10/24 | 24/24 |
| Q13 phrase ranking | 269.25 | 528.56 | 265.10 | 1.00× | 1.67× | 12/24 | 23/24 |
| report-Q14-100 | 433.88 | 993.70 | 437.51 | 0.97× | 2.12× | 9/24 | 23/24 |
| report-Q15-100 | 425.21 | 623.58 | 402.05 | 1.03× | 1.49× | 15/24 | 21/24 |
| Q37 URL ranking | 27.37 | 56.12 | 27.14 | 1.01× | 2.04× | 15/24 | 24/24 |
| Q38 Title ranking | 13.76 | 37.34 | 15.21 | 0.95× | 2.55× | 7/24 | 24/24 |
| phrases8 | 30.09 | 40.52 | 32.00 | 0.99× | 1.30× | 10/24 | 21/24 |
| top8 | 38.54 | 55.26 | 35.16 | 0.99× | 1.29× | 11/24 | 21/24 |
| report-Q14-8 | 49.04 | 77.55 | 51.78 | 0.95× | 1.53× | 8/24 | 22/24 |
| report-Q15-8 | 53.78 | 63.85 | 55.34 | 1.00× | 1.16× | 11/24 | 21/24 |
| self-spread-group | 12.64 | 19.53 | 12.25 | 1.01× | 1.52× | 14/24 | 24/24 |
| self-many-group | 46.36 | 45.79 | 48.31 | 1.00× | 0.94× | 12/24 | 9/24 |
| self-hot-group | 13.68 | 20.12 | 13.89 | 1.00× | 1.48× | 12/24 | 24/24 |
| self-many-exact | 30.94 | 38.69 | 30.93 | 0.98× | 1.27× | 10/24 | 19/24 |
| many-dense-SNAPPY-group | 80.69 | 47.28 | 82.42 | 1.02× | 0.57× | 13/24 | 0/24 |
| exact-Title-8 | 127.13 | 175.25 | 135.84 | 0.94× | 1.28× | 10/24 | 22/24 |
| exact-URL-8 | 120.86 | 177.39 | 139.21 | 0.87× | 1.35× | 9/24 | 21/24 |
| exact-Referer-8 | 115.17 | 156.59 | 130.13 | 0.90× | 1.25× | 4/24 | 20/24 |
| short-be7-group | 3.16 | 4.60 | 3.14 | 0.99× | 1.41× | 11/24 | 21/24 |
| short-collisions-exact | 3.54 | 3.55 | 3.59 | 1.04× | 1.13× | 16/24 | 16/24 |
| large-1-exact | 14.41 | 11.92 | 14.61 | 1.03× | 0.75× | 13/24 | 1/24 |
| large-2-exact | 28.70 | 22.47 | 26.61 | 1.04× | 0.80× | 15/24 | 2/24 |
| large-4-exact | 55.96 | 41.81 | 66.09 | 0.82× | 0.64× | 4/24 | 0/24 |
| large-12-exact | 235.16 | 132.49 | 193.57 | 1.15× | 0.66× | 22/24 | 1/24 |
| short-be3-group | 3.42 | 4.90 | 3.13 | 1.02× | 1.54× | 14/24 | 24/24 |
| mix-high | 16.41 | 11.72 | 16.16 | 0.98× | 0.71× | 9/24 | 0/24 |
| mix-long | 17.59 | 16.82 | 16.48 | 1.02× | 0.98× | 13/24 | 9/24 |
| composite-wide | 25.93 | 17.97 | 25.57 | 1.03× | 0.71× | 16/24 | 1/24 |

[seven47-a](seven47-a.csv) · [seven47-b](seven47-b.csv)

