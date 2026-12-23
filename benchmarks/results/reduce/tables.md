## Original per-key merge versus worker reduction

[First](mirror.csv) and [repeat](time.csv) on the same final binaries.

| Workload | Original ms | New ms | DuckDB ms | Original / new | DuckDB / new | Wins vs original |
|---|---:|---:|---:|---:|---:|---:|
| global-random-256 | 19.35 | 19.66 | 38.00 | 0.99× | 1.96× | 5/14 |
| global-random-32768 | 45.49 | 36.34 | 42.00 | 1.27× | 1.15× | 14/14 |
| global-random-131072 | 87.82 | 54.52 | 43.00 | 1.62× | 0.80× | 14/14 |
| global-ordered-131072 | 80.04 | 47.85 | 38.50 | 1.66× | 0.83× | 12/14 |
| global-hot-131072 | 65.83 | 45.65 | 43.00 | 1.44× | 0.93× | 14/14 |
| global-miss-131072 | 88.89 | 57.10 | 39.00 | 1.55× | 0.70× | 14/14 |
| grouped-random-256 | 20.16 | 20.20 | 48.50 | 1.00× | 2.42× | 7/14 |
| grouped-random-32768 | 45.80 | 36.72 | 54.50 | 1.24× | 1.50× | 14/14 |
| grouped-random-131072 | 94.43 | 57.31 | 60.00 | 1.59× | 1.02× | 12/14 |
| grouped-ordered-131072 | 85.33 | 52.17 | 59.50 | 1.75× | 1.17× | 14/14 |
| grouped-hot-131072 | 68.18 | 48.98 | 59.50 | 1.41× | 1.22× | 14/14 |
| grouped-miss-131072 | 85.97 | 57.17 | 48.50 | 1.50× | 0.84× | 14/14 |

## Scheduling, selectivity and group cardinality

[First](controls.csv) and [repeat](controls-repeat.csv).

| Workload | Original ms | New ms | DuckDB ms | Original / new | DuckDB / new | Wins vs original |
|---|---:|---:|---:|---:|---:|---:|
| global-serial | 94.62 | 87.67 | 138.06 | 1.01× | 1.54× | 7/14 |
| global-selective | 35.86 | 35.99 | 31.64 | 1.06× | 0.97× | 9/14 |
| global-dynamic | 108.77 | 73.30 | 47.50 | 1.48× | 0.66× | 14/14 |
| grouped-serial | 85.59 | 84.51 | 216.32 | 1.01× | 2.59× | 9/14 |
| grouped-selective | 31.43 | 30.16 | 30.45 | 1.03× | 1.01× | 11/14 |
| grouped-dynamic | 101.88 | 81.72 | 58.84 | 1.39× | 0.77× | 13/14 |
| duplicate | 99.77 | 63.69 | 90.98 | 1.55× | 1.43× | 13/14 |
| wide | 97.00 | 71.83 | 76.96 | 1.35× | 1.06× | 14/14 |
| unique | 158.69 | 173.53 | 204.05 | 0.93× | 1.17× | 3/14 |

## Experimental shared output

Original here means the current private output hash. New means the experimental shared hash. [First](shared.csv) and [repeat](shared-repeat.csv).

| Workload | Original ms | New ms | DuckDB ms | Original / new | DuckDB / new | Wins vs original |
|---|---:|---:|---:|---:|---:|---:|
| d131072 | 72.15 | 64.14 | 72.88 | 1.02× | 1.15× | 8/14 |
| duplicate | 78.08 | 72.89 | 111.04 | 1.01× | 1.45× | 7/14 |
| wide | 168.74 | 195.76 | 145.01 | 1.11× | 1.03× | 11/14 |
| unique | 196.26 | 201.02 | 240.08 | 0.97× | 1.19× | 6/14 |

## Intermediate implementation

[Worker reduction before reusing slot offsets](initial.csv) compared with the original merge.

| Workload | Original ms | New ms | DuckDB ms | Original / new | DuckDB / new | Wins vs original |
|---|---:|---:|---:|---:|---:|---:|
| global-random-256 | 24.97 | 24.31 | 48.00 | 1.11× | 1.99× | 5/7 |
| global-random-32768 | 49.45 | 37.27 | 40.00 | 1.33× | 1.05× | 7/7 |
| global-random-131072 | 85.90 | 54.16 | 42.00 | 1.53× | 0.79× | 7/7 |
| global-ordered-131072 | 87.43 | 49.36 | 44.00 | 1.77× | 0.87× | 7/7 |
| global-hot-131072 | 62.62 | 45.88 | 42.00 | 1.36× | 0.92× | 6/7 |
| global-miss-131072 | 94.22 | 57.15 | 37.00 | 1.65× | 0.65× | 7/7 |
| grouped-random-256 | 20.34 | 21.26 | 50.00 | 1.01× | 2.21× | 4/7 |
| grouped-random-32768 | 46.55 | 37.77 | 56.00 | 1.22× | 1.41× | 6/7 |
| grouped-random-131072 | 97.93 | 60.09 | 64.00 | 1.51× | 0.97× | 6/7 |
| grouped-ordered-131072 | 98.14 | 60.20 | 66.00 | 1.75× | 1.12× | 7/7 |
| grouped-hot-131072 | 67.80 | 50.98 | 59.00 | 1.29× | 1.18× | 6/7 |
| grouped-miss-131072 | 94.94 | 61.92 | 54.00 | 1.56× | 0.79× | 7/7 |

## Public fact files with generated small dimensions

[First](public.csv) and [repeat](public-repeat.csv). All outputs matched.
Timings varied sharply across both passes, including a 3,748 ms DuckDB
SF10 round and a 1,113 ms original-reader round. Use these as correctness
controls. A stable speedup on these workloads remains unconfirmed.

| Workload | Original ms | New ms | DuckDB ms | Original / new | DuckDB / new | Wins vs original |
|---|---:|---:|---:|---:|---:|---:|
| taxi | 106.44 | 96.97 | 133.50 | 1.05× | 1.34× | 8/14 |
| click | 251.76 | 240.94 | 352.00 | 1.09× | 1.36× | 8/14 |
| sf10 | 416.53 | 328.48 | 653.00 | 1.23× | 1.95× | 10/14 |
