# Complete list per engine · v47 · 18 queries

Each engine visits every query once before switching. 16 measured rounds per query, plus one warmup list per engine in each direction. The first engine alternates by round. The second campaign reverses query order. One DuckDB 2.0.1 process stays open per direction, with eight threads. Each ZeroLang call starts a new process with the same CPU budget. Times include output. Query setup and validation are outside the timer. Every result matches the original 18-query run. The guest keeps its page cache between queries and sweeps. Disk reads are allowed. This test is separate from the published back-to-back comparisons.

Each summed speedup uses a sum of per-query medians. The sweep column instead gives the median of the complete time ratios for corresponding passes. A positive gap is the time ZeroLang must save to take half of DuckDB’s summed time. The 14 and four are subsets of the same passes.

| Direction | Queries | Geometric | ZeroLang ms | DuckDB ms | Summed | Gap ms | Sweep | Sweeps ≥ 2× |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Forward | All | 1.76× | 4663.52 | 7878.52 | 1.69× | +724.26 | 2.00× | 4/8 |
| Forward | Original 14 | 1.74× | 2933.96 | 4825.25 | 1.64× | +521.34 | 1.67× | 2/8 |
| Forward | Added four | 1.80× | 1729.55 | 3053.26 | 1.77× | +202.92 | 1.82× | 3/8 |
| Reverse | All | 2.72× | 4261.45 | 9485.05 | 2.23× | -481.07 | 2.10× | 5/8 |
| Reverse | Original 14 | 3.01× | 2494.09 | 5802.12 | 2.33× | -406.98 | 2.47× | 7/8 |
| Reverse | Added four | 1.90× | 1767.37 | 3682.93 | 2.08× | -74.10 | 1.84× | 2/8 |
| Both | All | 2.10× | 4395.28 | 8303.94 | 1.89× | +243.32 | 2.10× | 9/16 |
| Both | Original 14 | 2.18× | 2695.27 | 5053.31 | 1.87× | +168.62 | 2.15× | 9/16 |
| Both | Added four | 1.87× | 1700.01 | 3250.63 | 1.91× | +74.70 | 1.84× | 5/16 |

## Paired queries

Engine medians in milliseconds. Speedups are medians of per-round DuckDB / ZeroLang times. The remaining columns give median whole-guest CPU time in milliseconds and the number of calls reporting block reads, ZeroLang first. Guest reads can hit the host cache.

| Query | ZeroLang | DuckDB | Forward | Reverse | All | CPU | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 38.81 | 63.20 | 1.06× | 3.26× | 1.81× | 160.2 / 383.8 | 13 / 16 |
| Hits regions | 9.69 | 13.62 | 1.00× | 2.18× | 1.38× | 41.6 / 69.4 | 13 / 16 |
| SF10 lineitem | 146.82 | 175.35 | 0.81× | 2.67× | 1.13× | 669.4 / 1299.5 | 15 / 16 |
| Q2 count | 8.64 | 33.92 | 3.40× | 5.71× | 4.04× | 39.2 / 204.3 | 8 / 6 |
| Q8 grouped count | 5.43 | 38.18 | 6.85× | 9.27× | 7.34× | 29.5 / 230.5 | 5 / 7 |
| URL nonempty | 35.67 | 100.54 | 1.63× | 4.76× | 2.79× | 116.8 / 556.1 | 16 / 16 |
| Title nonempty | 84.31 | 157.69 | 1.30× | 2.23× | 1.80× | 444.4 / 986.1 | 16 / 16 |
| Model nonempty | 2.10 | 8.78 | 3.79× | 5.09× | 4.44× | 6.3 / 34.0 | 12 / 11 |
| Q37 URL ranking | 37.37 | 77.82 | 1.74× | 2.30× | 2.05× | 177.8 / 299.6 | 11 / 13 |
| Q38 Title ranking | 17.50 | 43.86 | 2.04× | 3.42× | 2.41× | 73.9 / 185.3 | 13 / 15 |
| Q5 distinct users | 260.82 | 423.39 | 1.33× | 2.25× | 1.51× | 1645.7 / 3143.8 | 9 / 6 |
| Q6 distinct phrases | 399.00 | 455.43 | 1.03× | 1.20× | 1.09× | 2845.4 / 3492.5 | 8 / 3 |
| Q13 phrase ranking | 439.66 | 711.63 | 1.38× | 1.60× | 1.38× | 3030.6 / 5514.9 | 7 / 4 |
| Q21 URL contains | 1209.46 | 2749.91 | 2.25× | 2.77× | 2.56× | 6957.8 / 21479.7 | 16 / 16 |
| Q9 distinct users by region | 481.55 | 631.79 | 1.36× | 1.14× | 1.27× | 3011.5 / 4735.6 | 16 / 15 |
| Q11 distinct users by model | 75.60 | 192.94 | 2.24× | 2.46× | 2.24× | 465.8 / 1381.6 | 16 / 15 |
| Q14 distinct users by phrase | 630.13 | 1475.70 | 2.41× | 2.27× | 2.41× | 4163.5 / 11323.9 | 12 / 15 |
| Q15 engine and phrase ranking | 512.73 | 950.19 | 1.44× | 2.03× | 1.79× | 3444.3 / 7263.1 | 16 / 16 |

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [soloFirst47-a-load](soloFirst47-a-load.csv) | 835 | 1,295 | 29,578 | 28 | 192,878 | 192,182 | [Before](soloFirst47-a-load-start.txt) · [After](soloFirst47-a-load-end.txt) |
| [soloFirst47-b-load](soloFirst47-b-load.csv) | 189 | 0 | 16,991 | 26 | 190,036 | 186,902 | [Before](soloFirst47-b-load-start.txt) · [After](soloFirst47-b-load-end.txt) |

[soloFirst47-a](soloFirst47-a.csv) · [soloFirst47-b](soloFirst47-b.csv)
