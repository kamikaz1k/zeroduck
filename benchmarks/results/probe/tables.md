# Join build and probe measurements

| Build | Keys | Previous ms | New ms | Paired speedup |
|---|---:|---:|---:|---:|
| scalar | 256 | 1.04 | 1.01 | 1.01× |
| scalar | 32768 | 5.13 | 2.25 | 2.28× |
| scalar | 131072 | 9.06 | 3.49 | 2.64× |
| grouped | 256 | 1.01 | 1.02 | 0.98× |
| grouped | 32768 | 4.57 | 2.11 | 2.15× |
| grouped | 131072 | 9.39 | 4.37 | 2.13× |

| Worker workload | Samples before / after | First write | Measure loop | Prefault region after |
|---|---:|---:|---:|---:|
| random256 | 297 / 271 | 1 / 1 | 113 / 99 | 0 |
| random32768 | 1105 / 928 | 250 / 0 | 367 / 418 | 14 |
| random131072 | 2191 / 1215 | 605 / 0 | 532 / 448 | 13 |
| ordered131072 | 1720 / 1121 | 500 / 0 | 506 / 481 | 14 |
| hot131072 | 1409 / 636 | 513 / 0 | 322 / 238 | 19 |
| miss131072 | 2169 / 1171 | 558 / 0 | 380 / 355 | 11 |

## reduce

[First](reduce.csv) · [Repeat](reduce-repeat.csv)

| Workload | Original ms | New ms | DuckDB ms | Original / new | DuckDB / new | Wins vs original |
|---|---:|---:|---:|---:|---:|---:|
| global-random-256 | 19.21 | 19.56 | 41.00 | 1.00× | 2.07× | 7/14 |
| global-random-32768 | 39.77 | 28.94 | 42.00 | 1.36× | 1.45× | 13/14 |
| global-random-131072 | 56.61 | 35.09 | 41.50 | 1.62× | 1.14× | 14/14 |
| global-ordered-131072 | 49.69 | 30.77 | 36.50 | 1.62× | 1.18× | 14/14 |
| global-hot-131072 | 43.58 | 26.11 | 43.50 | 1.68× | 1.53× | 14/14 |
| global-miss-131072 | 60.72 | 37.73 | 40.50 | 1.70× | 1.13× | 14/14 |
| grouped-random-256 | 20.31 | 20.15 | 45.50 | 1.00× | 2.21× | 8/14 |
| grouped-random-32768 | 35.33 | 28.02 | 50.50 | 1.27× | 1.80× | 14/14 |
| grouped-random-131072 | 53.57 | 35.08 | 54.00 | 1.52× | 1.54× | 14/14 |
| grouped-ordered-131072 | 55.95 | 35.66 | 57.50 | 1.55× | 1.61× | 13/14 |
| grouped-hot-131072 | 45.92 | 30.48 | 54.50 | 1.56× | 1.85× | 14/14 |
| grouped-miss-131072 | 54.58 | 35.53 | 44.00 | 1.52× | 1.23× | 14/14 |

## sparse

[First](sparse.csv) · [Repeat](sparse-repeat.csv)

| Workload | Original ms | New ms | DuckDB ms | Original / new | DuckDB / new | Wins vs original |
|---|---:|---:|---:|---:|---:|---:|
| global-sparse | 68.46 | 48.41 | 52.50 | 1.43× | 1.14× | 13/14 |
| grouped-sparse | 64.48 | 48.22 | 65.00 | 1.38× | 1.37× | 14/14 |

## controls

[First](controls.csv) · [Repeat](controls-repeat.csv)

| Workload | Original ms | New ms | DuckDB ms | Original / new | DuckDB / new | Wins vs original |
|---|---:|---:|---:|---:|---:|---:|
| global-serial | 86.02 | 64.43 | 129.82 | 1.36× | 2.01× | 11/14 |
| global-selective | 29.94 | 24.20 | 32.03 | 1.27× | 1.22× | 13/14 |
| global-dynamic | 65.81 | 42.96 | 40.83 | 1.55× | 0.91× | 14/14 |
| grouped-serial | 87.07 | 63.07 | 224.73 | 1.38× | 3.56× | 14/14 |
| grouped-selective | 29.34 | 25.66 | 30.06 | 1.16× | 1.19× | 13/14 |
| grouped-dynamic | 69.89 | 45.63 | 55.57 | 1.52× | 1.26× | 12/14 |
| duplicate | 57.57 | 39.06 | 82.45 | 1.44× | 2.05× | 14/14 |
| wide | 68.53 | 50.88 | 75.71 | 1.35× | 1.49× | 12/14 |
| unique | 157.85 | 140.09 | 200.23 | 1.13× | 1.43× | 12/14 |

## public

[First](public.csv) · [Repeat](public-repeat.csv)

| Workload | Original ms | New ms | DuckDB ms | Original / new | DuckDB / new | Wins vs original |
|---|---:|---:|---:|---:|---:|---:|
| taxi | 63.97 | 66.64 | 73.00 | 1.01× | 1.14× | 8/14 |
| click | 178.57 | 191.24 | 219.00 | 0.97× | 1.22× | 3/14 |
| sf10 | 217.90 | 219.26 | 275.50 | 1.00× | 1.34× | 7/14 |

## Same reader with page preparation disabled versus enabled

Original in this table is the forced-failure control. New is the default.

| Workload | Original ms | New ms | DuckDB ms | Original / new | DuckDB / new | Wins vs original |
|---|---:|---:|---:|---:|---:|---:|
| global-limit-10 | 26.17 | 35.01 | 35.00 | 0.66× | 1.07× | 2/7 |
| global-limit-262144 | 52.37 | 43.28 | 41.00 | 1.21× | 1.09× | 4/7 |
| grouped-limit-10 | 24.69 | 26.67 | 30.00 | 0.95× | 1.04× | 1/7 |
| grouped-limit-262144 | 46.33 | 36.11 | 55.00 | 1.36× | 1.55× | 7/7 |
