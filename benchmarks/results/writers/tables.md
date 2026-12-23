| Case-workers | Candidate ms | Control ms | DuckDB ms | Control / candidate | DuckDB / candidate |
|---|---:|---:|---:|---:|---:|
| Q37-100m-8 | 114.22 | 115.86 | 107.02 | 0.98× | 0.93× |
| Q38-100m-8 | 65.70 | 65.06 | 62.62 | 1.01× | 0.93× |

| Case-workers | Candidate ms | Control ms | DuckDB ms | Control / candidate | DuckDB / candidate |
|---|---:|---:|---:|---:|---:|
| july-100m-8 | 13.64 | 13.78 | 27.23 | 0.99× | 1.97× |
| day-window-100m-8 | 13.39 | 13.38 | 28.31 | 1.00× | 2.04× |
| no-hits-100m-8 | 13.89 | 14.02 | 29.08 | 1.02× | 2.10× |
| partial-100m-8 | 14.64 | 14.29 | 29.02 | 0.98× | 1.98× |

| Case-workers | ZeroLang ms | DuckDB ms | DuckDB / ZeroLang |
|---|---:|---:|---:|
| arrow-normal | 13.18 | 15.82 | 1.14× |
| arrow-reordered | 13.00 | 25.41 | 1.94× |
| duck-normal | 10.84 | 15.36 | 1.50× |
| duck-reordered | 11.37 | 21.92 | 2.04× |

