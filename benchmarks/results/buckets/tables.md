## Full URL top ten, three measured pairs per run

| Trial | Reader median ms | DuckDB median ms | Median paired speedup | Paired range |
|---|---:|---:|---:|---:|
| [full](full.csv) | 7,824 | 23,619 | 2.26× | 1.94–3.84× |
| [higher](higher.csv) | 11,561 | 24,229 | 2.35× | 1.96–3.26× |
| [final-full](final-full.csv) | 9,055 | 24,880 | 2.43× | 1.91–5.96× |

## Eight-shard groups against v27

| Case-workers | Candidate ms | Control ms | DuckDB ms | Control / candidate | DuckDB / candidate |
|---|---:|---:|---:|---:|---:|
| URL-8m-8 | 339.64 | 528.14 | 304.17 | 1.46× | 0.90× |
| Title-8m-8 | 523.30 | 544.88 | 456.99 | 1.06× | 0.89× |
| Referer-8m-8 | 439.30 | 599.83 | 420.65 | 1.31× | 0.92× |
| SearchPhrase-8m-8 | 153.73 | 170.21 | 91.45 | 1.07× | 0.55× |

## Full two-column counts against the reader before range pruning

| Case-workers | Candidate ms | Control ms | DuckDB ms | Control / candidate | DuckDB / candidate |
|---|---:|---:|---:|---:|---:|
| july-100m-8 | 14.82 | 19.51 | 30.03 | 1.26× | 2.01× |
| day-window-100m-8 | 15.73 | 15.99 | 30.86 | 0.98× | 2.02× |
| no-hits-100m-8 | 14.17 | 16.45 | 28.29 | 0.98× | 1.93× |
| partial-100m-8 | 19.22 | 100.26 | 43.13 | 5.22× | 2.08× |

