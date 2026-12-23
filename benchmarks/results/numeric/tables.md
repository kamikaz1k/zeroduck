## [release](release.csv)

| Case-workers | ZeroLang ms | DuckDB ms | DuckDB / ZeroLang |
|---|---:|---:|---:|
| yellow-distance-8 | 112.88 | 98.86 | 1.12× |
| yellow-range-8 | 72.10 | 88.61 | 1.21× |
| yellow-same-8 | 28.51 | 41.59 | 1.46× |
| yellow-zone-8 | 75.59 | 98.08 | 1.24× |
| taxi-float-distance-8 | 47.90 | 58.80 | 1.23× |
| taxi-float-range-8 | 59.62 | 69.32 | 1.17× |
| taxi-float-same-8 | 34.43 | 42.39 | 1.23× |
| taxi-float-zone-8 | 74.19 | 125.48 | 1.56× |
| yellow-distance-1 | 235.37 | 348.45 | 1.54× |
| yellow-range-1 | 350.14 | 385.04 | 1.10× |
| yellow-same-1 | 134.88 | 194.92 | 1.44× |
| yellow-zone-1 | 417.94 | 460.00 | 1.15× |
| taxi-float-distance-1 | 196.55 | 276.58 | 1.57× |
| taxi-float-range-1 | 298.73 | 348.02 | 1.22× |
| taxi-float-same-1 | 113.78 | 174.45 | 1.53× |
| taxi-float-zone-1 | 302.12 | 400.21 | 1.32× |

## [fused](fused.csv)

| Case-workers | Candidate ms | Control ms | DuckDB ms | Control / candidate | DuckDB / candidate |
|---|---:|---:|---:|---:|---:|
| yellow-distance-8 | 61.41 | 68.73 | 97.98 | 1.09× | 1.58× |
| yellow-range-8 | 112.49 | 177.26 | 151.23 | 1.17× | 1.38× |
| yellow-same-8 | 30.98 | 52.78 | 49.51 | 1.63× | 1.44× |
| yellow-zone-8 | 99.34 | 98.12 | 122.20 | 1.11× | 1.22× |
| taxi-float-distance-8 | 65.26 | 100.59 | 123.06 | 1.15× | 1.75× |
| taxi-float-range-8 | 70.00 | 75.61 | 86.44 | 1.10× | 1.48× |
| taxi-float-same-8 | 38.79 | 56.37 | 64.94 | 1.32× | 1.48× |
| taxi-float-zone-8 | 80.44 | 102.26 | 108.10 | 1.21× | 1.45× |
| yellow-distance-1 | 229.32 | 311.20 | 335.35 | 1.32× | 1.45× |
| yellow-range-1 | 342.27 | 390.25 | 386.50 | 1.14× | 1.12× |
| yellow-same-1 | 131.29 | 259.01 | 197.40 | 1.98× | 1.53× |
| yellow-zone-1 | 361.06 | 420.85 | 441.70 | 1.16× | 1.20× |
| taxi-float-distance-1 | 169.07 | 224.18 | 257.32 | 1.36× | 1.54× |
| taxi-float-range-1 | 238.42 | 292.02 | 324.12 | 1.21× | 1.32× |
| taxi-float-same-1 | 110.71 | 204.28 | 172.75 | 1.85× | 1.56× |
| taxi-float-zone-1 | 281.91 | 326.06 | 389.31 | 1.16× | 1.39× |

## [tag-small](tag-small.csv)

| Case-workers | Candidate ms | Control ms | DuckDB ms | Control / candidate | DuckDB / candidate |
|---|---:|---:|---:|---:|---:|
| Q11-8m-8 | 41.73 | 42.70 | 29.43 | 1.02× | 0.69× |
| Q14-8m-8 | 275.10 | 280.98 | 138.96 | 1.02× | 0.52× |

## [tag100](tag100.csv)

| Case-workers | Candidate ms | Control ms | DuckDB ms | Control / candidate | DuckDB / candidate |
|---|---:|---:|---:|---:|---:|
| Q14-100m-8 | 1640.21 | 2012.20 | 1266.70 | 1.15× | 0.76× |

## [tag-pairs](tag-pairs.csv)

| Case-workers | Candidate ms | Control ms | DuckDB ms | Control / candidate | DuckDB / candidate |
|---|---:|---:|---:|---:|---:|
| Q15-8m-8 | 185.93 | 191.15 | 101.73 | 0.98× | 0.53× |
| Q15-8m-1 | 517.62 | 471.80 | 455.43 | 0.91× | 0.82× |
| Q15-100m-8 | 1688.27 | 2533.01 | 1325.13 | 1.56× | 0.82× |

## [tag-url](tag-url.csv)

| Case-workers | Candidate ms | Control ms | DuckDB ms | Control / candidate | DuckDB / candidate |
|---|---:|---:|---:|---:|---:|
| Q34-8m-8-p1 | 469.87 | 523.96 | 410.49 | 1.12× | 0.77× |

