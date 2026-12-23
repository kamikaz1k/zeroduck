# Matched string reads

The fixed-size baseline is v15. For projections, Original and New both run the current reader on different files. Ratios are medians of paired times.

## One worker, eight shards

| Workload | Original ms | New ms | DuckDB ms | Original / new | DuckDB / new | Wins vs original |
|---|---:|---:|---:|---:|---:|---:|
| URL-empty | 458.44 | 362.88 | 225.00 | 1.24× | 0.60× | 7/7 |
| URL-present | 435.66 | 395.19 | 570.00 | 1.08× | 1.44× | 7/7 |
| Title-empty | 698.35 | 651.76 | 818.00 | 1.07× | 1.23× | 5/7 |
| prefix | 477.88 | 401.89 | 848.00 | 1.19× | 2.13× | 7/7 |
| membership | 42.12 | 49.82 | 78.00 | 0.93× | 1.69× | 2/7 |
| substring | 848.39 | 748.02 | 1169.00 | 1.14× | 1.57× | 7/7 |

## Eight workers, eight shards, two runs

| Workload | Original ms | New ms | DuckDB ms | Original / new | DuckDB / new | Wins vs original |
|---|---:|---:|---:|---:|---:|---:|
| URL-empty | 106.11 | 95.84 | 78.00 | 1.09× | 0.80× | 12/14 |
| URL-present | 104.57 | 99.25 | 168.50 | 1.09× | 1.67× | 11/14 |
| Title-empty | 192.13 | 173.00 | 223.00 | 1.09× | 1.23× | 13/14 |
| prefix | 125.57 | 112.18 | 217.00 | 1.08× | 2.11× | 11/14 |
| membership | 10.85 | 10.47 | 23.00 | 1.01× | 1.80× | 9/14 |
| substring | 152.45 | 150.27 | 268.50 | 1.04× | 1.79× | 8/14 |

## Worker PC samples

| URL filter | Samples | Snappy loops | Byte comparison | Other |
|---|---:|---:|---:|---:|
| eq | 2249 | 87.1% | 5.3% | 7.6% |
| ne | 2315 | 84.4% | 5.0% | 10.7% |
| starts_with | 2493 | 80.9% | 9.4% | 9.7% |
| contains | 4728 | 42.5% | 52.3% | 5.1% |

## Eight workers, projected Parquet with compression set to snappy

| Workload | Original ms | New ms | DuckDB ms | Original / new | DuckDB / new | Wins vs original |
|---|---:|---:|---:|---:|---:|---:|
| URL-empty | 103.56 | 102.36 | 86.00 | 1.02× | 0.82× | 4/7 |
| URL-present | 106.16 | 96.75 | 182.00 | 1.10× | 1.83× | 6/7 |
| Title-empty | 186.34 | 184.35 | 226.00 | 0.99× | 1.20× | 3/7 |
| prefix | 98.65 | 94.06 | 194.00 | 1.04× | 2.08× | 5/7 |
| membership | 9.97 | 9.14 | 20.00 | 1.16× | 2.34× | 6/7 |
| substring | 132.78 | 133.56 | 244.00 | 0.99× | 1.79× | 3/7 |

## Eight workers, projected Parquet with compression set to none

| Workload | Original ms | New ms | DuckDB ms | Original / new | DuckDB / new | Wins vs original |
|---|---:|---:|---:|---:|---:|---:|
| URL-empty | 98.40 | 240.34 | 159.00 | 0.42× | 0.58× | 0/7 |
| URL-present | 112.07 | 229.29 | 320.00 | 0.49× | 1.28× | 0/7 |
| Title-empty | 199.29 | 294.23 | 345.00 | 0.63× | 1.16× | 0/7 |
| prefix | 174.91 | 219.68 | 429.00 | 0.56× | 1.68× | 1/7 |
| membership | 10.23 | 9.19 | 21.00 | 1.31× | 2.35× | 6/7 |
| substring | 157.74 | 287.89 | 372.00 | 0.55× | 1.18× | 0/7 |
