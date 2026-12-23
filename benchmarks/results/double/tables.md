| Case-workers | Candidate ms | Control ms | DuckDB ms | Control / candidate | DuckDB / candidate |
|---|---:|---:|---:|---:|---:|
| fare-8 | 42.84 | 44.24 | 74.77 | 1.03× | 1.68× |
| pair-8 | 64.96 | 71.48 | 146.45 | 1.02× | 1.91× |
| distance-8 | 41.29 | 41.71 | 59.79 | 1.07× | 1.45× |
| grouped-8 | 77.79 | 103.55 | 146.00 | 1.07× | 1.80× |
| grouped-pair-8 | 125.14 | 133.70 | 225.55 | 1.08× | 1.77× |
| fare-1 | 214.19 | 203.01 | 353.58 | 0.99× | 1.62× |
| pair-1 | 325.35 | 323.13 | 574.37 | 1.00× | 1.77× |
| distance-1 | 173.73 | 176.85 | 223.04 | 1.04× | 1.33× |
| grouped-1 | 385.22 | 393.60 | 624.79 | 1.01× | 1.61× |
| grouped-pair-1 | 558.74 | 546.04 | 984.71 | 0.99× | 1.75× |

| Case-workers | ZeroLang ms | DuckDB ms | DuckDB / ZeroLang |
|---|---:|---:|---:|
| Q11-8m-8 | 55.10 | 27.60 | 0.64× |
| Q14-8m-8 | 543.27 | 152.43 | 0.35× |

| Case-workers | ZeroLang ms | DuckDB ms | DuckDB / ZeroLang |
|---|---:|---:|---:|
| Q11-8m-8-p2 | 55.36 | 24.36 | 0.43× |
| Q14-8m-8-p2 | 335.90 | 148.58 | 0.45× |

| Case-workers | ZeroLang ms | DuckDB ms | DuckDB / ZeroLang |
|---|---:|---:|---:|
| Q11-8m-8-p4 | 105.79 | 27.32 | 0.25× |
| Q14-8m-8-p4 | 583.97 | 145.59 | 0.25× |

