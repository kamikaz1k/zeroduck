# Shared scans and exact aggregates

[Method and validation](README.md)

Times are median milliseconds across seven warm trials. Speedups are
medians of paired ratios. Above one favors the candidate. The suffix
is the worker count. All timings use resident DuckDB 2.0.1.

The ClickBench reads use nonempty SearchPhrase, URL containing google,
nonempty SearchPhrase combined with CounterID above 100, or ResolutionWidth
of at least 1280. The first three aggregate RegionID and ResolutionWidth.
The last aggregates RegionID and UserID. Taxi reads use the first eight
yellow taxi shards. TPC-H uses balanced SF1 unless labeled decimal.

## Release reader

Two complete v24 processes, one per measure. [Trials](release.csv) · [Queries and hashes](release.log)

| Case-workers | Candidate ms | Control ms | DuckDB ms | Control / candidate | DuckDB / candidate |
|---|---:|---:|---:|---:|---:|
| hits-search-8 | 55.14 | 91.00 | 70.77 | 1.70× | 1.26× |
| hits-url-8 | 134.57 | 335.02 | 250.35 | 2.52× | 1.69× |
| hits-two-8 | 59.97 | 101.70 | 72.14 | 1.78× | 1.24× |
| hits-int-8 | 22.19 | 32.45 | 39.85 | 1.49× | 1.78× |
| tpch-8 | 25.29 | 34.23 | 33.97 | 1.36× | 1.35× |
| taxi-8 | 50.88 | 65.56 | 69.59 | 1.35× | 1.46× |
| hits-search-1 | 183.83 | 308.35 | 326.57 | 1.67× | 1.82× |
| hits-url-1 | 724.71 | 1463.11 | 1052.42 | 2.02× | 1.42× |
| hits-two-1 | 195.32 | 352.57 | 333.58 | 1.81× | 1.67× |
| hits-int-1 | 88.57 | 133.43 | 147.83 | 1.48× | 1.66× |
| tpch-1 | 115.41 | 135.21 | 166.62 | 1.19× | 1.45× |
| taxi-1 | 277.15 | 364.99 | 361.32 | 1.33× | 1.33× |
| decimal-1 | 1.93 | 2.99 | 4.43 | 1.46× | 2.06× |

## Release reader on 100 ClickBench shards

Both engines evaluate one query with two measures. [Trials](release100.csv) · [Queries and hashes](release100.log)

| Case-workers | ZeroLang ms | DuckDB ms | DuckDB / ZeroLang |
|---|---:|---:|---:|
| hits100-search-8 | 453.75 | 663.89 | 1.49× |
| hits100-url-8 | 3875.82 | 5059.55 | 1.31× |

## Eight-row selection skip

Same feature set before the skip. [Trials](mask.csv) · [Queries and hashes](mask.log)

| Case-workers | Candidate ms | Control ms | DuckDB ms | Control / candidate | DuckDB / candidate |
|---|---:|---:|---:|---:|---:|
| scattered-1 | 52.13 | 57.42 | 117.11 | 1.09× | 2.28× |
| clustered-1 | 46.02 | 50.89 | 26.27 | 1.10× | 0.56× |
| dense-1 | 53.42 | 54.70 | 124.11 | 1.04× | 2.26× |
| hits-rare-1 | 64.36 | 77.85 | 96.61 | 1.20× | 1.52× |
| hits-mixed-1 | 25.01 | 26.29 | 11.36 | 1.03× | 0.43× |
| tpch-small-1 | 68.35 | 74.02 | 162.04 | 1.07× | 2.33× |
| taxi-rare-1 | 181.12 | 217.73 | 151.21 | 1.22× | 0.86× |
| taxi-airport-1 | 221.10 | 235.11 | 237.28 | 1.05× | 1.05× |
| taxi-mixed-1 | 277.64 | 282.50 | 353.68 | 1.02× | 1.27× |
| scattered-8 | 16.68 | 16.97 | 30.36 | 1.03× | 1.82× |
| clustered-8 | 16.11 | 18.16 | 19.36 | 1.11× | 1.18× |
| dense-8 | 22.45 | 20.03 | 43.58 | 0.96× | 1.93× |
| hits-rare-8 | 20.92 | 21.72 | 29.31 | 1.16× | 1.43× |
| hits-mixed-8 | 9.40 | 9.94 | 19.75 | 0.99× | 1.95× |
| tpch-small-8 | 18.52 | 18.78 | 32.83 | 1.03× | 1.76× |
| taxi-rare-8 | 41.27 | 40.61 | 38.40 | 1.22× | 1.05× |
| taxi-airport-8 | 39.63 | 43.72 | 45.99 | 1.12× | 1.17× |
| taxi-mixed-8 | 45.55 | 47.66 | 66.63 | 1.05× | 1.45× |

## SF1 DECIMAL columns

Same feature set before the skip. Range uses discount. Two also filters tax. [Trials](ranges.csv) · [Queries and hashes](ranges.log)

| Case-workers | Candidate ms | Control ms | DuckDB ms | Control / candidate | DuckDB / candidate |
|---|---:|---:|---:|---:|---:|
| sf1-range-1 | 119.57 | 114.95 | 151.58 | 0.95× | 1.29× |
| sf1-two-1 | 125.48 | 124.79 | 154.02 | 0.99× | 1.23× |
| sf1-range-8 | 31.21 | 31.95 | 39.33 | 1.00× | 1.24× |
| sf1-two-8 | 33.12 | 36.36 | 37.43 | 0.96× | 1.08× |

## Experimental byte reuse

Reader without the last-record check. PLAIN common-prefix controls. [Trials](reuse.csv) · [Queries and hashes](reuse.log)

| Case-workers | Candidate ms | Control ms | DuckDB ms | Control / candidate | DuckDB / candidate |
|---|---:|---:|---:|---:|---:|
| runs-8 | 26.00 | 25.63 | 29.07 | 0.94× | 1.10× |
| shuffle-8 | 40.86 | 40.18 | 40.17 | 1.04× | 1.05× |
| runs-1 | 58.19 | 68.39 | 73.40 | 1.13× | 1.26× |
| shuffle-1 | 143.27 | 145.21 | 97.15 | 1.10× | 0.72× |

## Experimental byte reuse on Q6

Reader without the last-record check. [Trials](phrases.csv) · [Queries and hashes](phrases.log)

| Case-workers | Candidate ms | Control ms | DuckDB ms | Control / candidate | DuckDB / candidate |
|---|---:|---:|---:|---:|---:|
| Q6-8m-8 | 164.41 | 176.64 | 72.55 | 1.03× | 0.46× |
| Q6-8m-1 | 344.64 | 377.69 | 287.73 | 1.05× | 0.87× |

## Experimental byte reuse at scale

Reader without the last-record check. [Trials](phrases100.csv) · [Queries and hashes](phrases100.log)

| Case-workers | Candidate ms | Control ms | DuckDB ms | Control / candidate | DuckDB / candidate |
|---|---:|---:|---:|---:|---:|
| Q6-100m-8 | 1052.87 | 1109.41 | 837.05 | 1.05× | 0.75× |

## First shared scan build

Two v24 processes. Before fractional cutoffs and mask skipping. [Trials](runs.csv) · [Queries and hashes](runs.log)

| Case-workers | Candidate ms | Control ms | DuckDB ms | Control / candidate | DuckDB / candidate |
|---|---:|---:|---:|---:|---:|
| hits-search-8 | 88.62 | 170.88 | 91.71 | 1.72× | 1.30× |
| hits-url-8 | 235.03 | 593.13 | 316.81 | 1.81× | 1.31× |
| hits-two-8 | 61.12 | 103.17 | 77.13 | 1.70× | 1.32× |
| hits-int-8 | 32.08 | 55.16 | 45.77 | 1.77× | 1.81× |
| tpch-8 | 27.54 | 42.01 | 42.34 | 1.63× | 1.56× |
| taxi-8 | 50.58 | 66.31 | 66.51 | 1.31× | 1.35× |
| hits-search-1 | 204.96 | 364.16 | 348.89 | 1.76× | 1.89× |
| hits-url-1 | 792.63 | 1467.54 | 1043.47 | 1.91× | 1.35× |
| hits-two-1 | 210.28 | 350.15 | 324.81 | 1.66× | 1.57× |
| hits-int-1 | 95.37 | 130.21 | 152.26 | 1.39× | 1.61× |
| tpch-1 | 107.16 | 138.06 | 168.71 | 1.26× | 1.54× |
| taxi-1 | 283.05 | 372.90 | 347.28 | 1.32× | 1.22× |
| decimal-1 | 1.96 | 2.96 | 4.45 | 1.49× | 2.20× |

## First shared scan at scale

Two v24 processes. The final row is a separate small decimal control. [Trials](large.csv) · [Queries and hashes](large.log)

| Case-workers | Candidate ms | Control ms | DuckDB ms | Control / candidate | DuckDB / candidate |
|---|---:|---:|---:|---:|---:|
| hits100-search-8 | 618.48 | 793.92 | 738.41 | 1.21× | 1.40× |
| hits100-url-8 | 4631.77 | 7870.13 | 4587.44 | 1.69× | 1.09× |
| decimal-8 | 4.64 | 7.00 | 4.68 | 1.34× | 0.92× |

