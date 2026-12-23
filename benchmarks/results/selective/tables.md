# Performance tables

## Selectivity by fact key cutoff

| Workload | Original ms | New ms | DuckDB ms | Original / new | DuckDB / new | Wins vs original |
|---|---:|---:|---:|---:|---:|---:|
| global-limit-10 | 25.86 | 23.10 | 32.00 | 1.15× | 1.25× | 11/14 |
| global-limit-4096 | 23.41 | 23.47 | 28.50 | 0.99× | 1.18× | 5/14 |
| global-limit-16384 | 24.64 | 25.28 | 31.50 | 0.99× | 1.23× | 6/14 |
| global-limit-262144 | 36.52 | 35.08 | 42.50 | 1.01× | 1.23× | 8/14 |
| grouped-limit-10 | 25.15 | 23.82 | 32.00 | 1.06× | 1.32× | 12/14 |
| grouped-limit-4096 | 26.72 | 26.50 | 35.00 | 1.03× | 1.30× | 10/14 |
| grouped-limit-16384 | 27.83 | 28.69 | 37.00 | 0.98× | 1.25× | 4/14 |
| grouped-limit-262144 | 40.14 | 37.18 | 64.50 | 1.09× | 1.59× | 12/14 |

## Single-thread string filters on shard 0

| Column | ZeroLang ms | DuckDB ms | Paired DuckDB / ZeroLang |
|---|---:|---:|---:|
| MobilePhoneModel | 5.52 | 8.00 | 1.42× |
| UTMSource | 5.44 | 6.00 | 1.11× |
| SearchPhrase | 8.87 | 12.00 | 1.40× |
| URL | 66.66 | 52.00 | 0.78× |
| Title | 74.52 | 109.00 | 1.42× |

## Eight-worker string filters on shards 0–7

| Column | ZeroLang ms | DuckDB ms | Paired DuckDB / ZeroLang |
|---|---:|---:|---:|
| MobilePhoneModel | 15.73 | 17.00 | 1.08× |
| UTMSource | 8.14 | 9.00 | 1.10× |
| SearchPhrase | 51.60 | 54.00 | 1.05× |
| URL | 129.93 | 79.00 | 0.64× |
| Title | 210.70 | 245.00 | 1.17× |

## Broad join controls

| Workload | Original ms | New ms | DuckDB ms | Original / new | DuckDB / new | Wins vs original |
|---|---:|---:|---:|---:|---:|---:|
| global-random-256 | 20.26 | 21.36 | 45.00 | 1.01× | 2.01× | 4/7 |
| global-random-32768 | 27.83 | 32.22 | 40.00 | 0.97× | 1.43× | 3/7 |
| global-random-131072 | 34.39 | 33.58 | 41.00 | 1.01× | 1.20× | 4/7 |
| global-ordered-131072 | 30.55 | 30.62 | 39.00 | 0.99× | 1.28× | 3/7 |
| global-hot-131072 | 27.82 | 28.12 | 45.00 | 0.99× | 1.49× | 2/7 |
| global-miss-131072 | 33.26 | 32.13 | 38.00 | 1.02× | 1.18× | 5/7 |
| grouped-random-256 | 19.26 | 19.02 | 46.00 | 1.01× | 2.38× | 4/7 |
| grouped-random-32768 | 28.92 | 28.40 | 51.00 | 1.01× | 1.80× | 6/7 |
| grouped-random-131072 | 36.19 | 34.66 | 64.00 | 1.05× | 1.70× | 4/7 |
| grouped-ordered-131072 | 36.88 | 33.95 | 59.00 | 1.02× | 1.65× | 4/7 |
| grouped-hot-131072 | 28.46 | 29.12 | 57.00 | 0.97× | 1.92× | 3/7 |
| grouped-miss-131072 | 36.37 | 36.07 | 50.00 | 0.98× | 1.40× | 3/7 |

## Rejected measure loop versus the selected implementation

In these rows Original is the selected reader and New is the paired-load experiment.

| Workload | Original ms | New ms | DuckDB ms | Original / new | DuckDB / new | Wins vs original |
|---|---:|---:|---:|---:|---:|---:|
| global-random-256 | 23.65 | 24.13 | 44.50 | 1.01× | 1.98× | 8/14 |
| global-random-32768 | 28.42 | 29.56 | 42.00 | 0.99× | 1.44× | 6/14 |
| global-random-131072 | 46.05 | 38.92 | 45.00 | 1.08× | 1.18× | 9/14 |
| global-ordered-131072 | 35.12 | 32.61 | 41.50 | 1.06× | 1.23× | 8/14 |
| global-hot-131072 | 26.89 | 26.72 | 40.50 | 1.03× | 1.56× | 9/14 |
| global-miss-131072 | 35.30 | 39.75 | 43.00 | 1.00× | 1.14× | 7/14 |
| grouped-random-256 | 19.55 | 19.97 | 48.50 | 0.99× | 2.36× | 6/14 |
| grouped-random-32768 | 28.99 | 30.30 | 56.50 | 0.98× | 1.83× | 5/14 |
| grouped-random-131072 | 38.92 | 37.87 | 60.50 | 1.02× | 1.57× | 9/14 |
| grouped-ordered-131072 | 32.28 | 32.59 | 54.50 | 1.00× | 1.69× | 6/14 |
| grouped-hot-131072 | 29.10 | 29.87 | 57.50 | 0.98× | 1.87× | 4/14 |
| grouped-miss-131072 | 35.33 | 35.70 | 53.00 | 0.99× | 1.42× | 4/14 |

| Workload | Original ms | New ms | DuckDB ms | Original / new | DuckDB / new | Wins vs original |
|---|---:|---:|---:|---:|---:|---:|
| taxi | 63.61 | 65.68 | 81.50 | 0.96× | 1.21× | 4/14 |
| click | 167.71 | 172.07 | 218.00 | 1.02× | 1.29× | 8/14 |
| sf10 | 218.51 | 212.35 | 270.50 | 1.02× | 1.28× | 8/14 |
