# Complete list per engine · v47 · 6 queries

Each engine visits every query once before switching. 16 measured rounds per query, plus one warmup list per engine in each direction. The first engine alternates by round. The second campaign reverses query order. One DuckDB 2.0.1 process stays open per direction, with eight threads. Each ZeroLang call starts a new process with the same CPU budget. Times include output. Query setup and validation are outside the timer. Every result matches the original 18-query run. The guest keeps its page cache between queries and sweeps. Disk reads are allowed. This test is separate from the published back-to-back comparisons.

Each summed speedup uses a sum of per-query medians. The sweep column instead gives the median of the complete time ratios for corresponding passes. A positive gap is the time ZeroLang must save to take half of DuckDB’s summed time. The 14 and four are subsets of the same passes.

| Direction | Queries | Geometric | ZeroLang ms | DuckDB ms | Summed | Gap ms | Sweep | Sweeps ≥ 2× |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Forward | All | 1.94× | 3114.78 | 5473.82 | 1.76× | +377.87 | 2.06× | 4/8 |
| Reverse | All | 1.92× | 2318.79 | 4421.45 | 1.91× | +108.06 | 1.95× | 3/8 |
| Both | All | 1.89× | 2572.32 | 4812.40 | 1.87× | +166.13 | 1.97× | 7/16 |

## Paired queries

Engine medians in milliseconds. Speedups are medians of per-round DuckDB / ZeroLang times. The remaining columns give median whole-guest CPU time in milliseconds and the number of calls reporting block reads, ZeroLang first. Guest reads can hit the host cache.

| Query | ZeroLang | DuckDB | Forward | Reverse | All | CPU | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q5 distinct users | 150.67 | 485.92 | 2.46× | 3.88× | 3.02× | 1012.4 / 3631.8 | 9 / 8 |
| Q6 distinct phrases | 311.07 | 526.69 | 2.10× | 1.41× | 1.57× | 2285.3 / 3997.5 | 9 / 4 |
| Q13 phrase ranking | 321.33 | 514.38 | 1.85× | 1.52× | 1.61× | 2324.2 / 3959.4 | 4 / 8 |
| Q21 URL contains | 746.41 | 1990.00 | 3.11× | 2.72× | 2.72× | 5104.7 / 15253.4 | 16 / 16 |
| Q9 distinct users by region | 374.28 | 502.60 | 1.44× | 1.79× | 1.76× | 2533.3 / 3891.6 | 15 / 11 |
| Q15 engine and phrase ranking | 668.57 | 792.80 | 1.24× | 1.25× | 1.24× | 4630.2 / 6096.9 | 15 / 14 |

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [work47-a-load](work47-a-load.csv) | 185 | 0 | 15,829 | 20 | 129,958 | 127,246 | [Before](work47-a-load-start.txt) · [After](work47-a-load-end.txt) |
| [work47-b-load](work47-b-load.csv) | 38 | 0 | 4,706 | 13 | 75,561 | 77,492 | [Before](work47-b-load-start.txt) · [After](work47-b-load-end.txt) |

[work47-a](work47-a.csv) · [work47-b](work47-b.csv)
## Fixed work around each call

This diagnostic launches eight independent copies of a verified loop before and after each query, outside the timer and outside the resource snapshots. Each program adds the integers 1 through 4,194,304, verifies timing calls and writes a fixed-size record. The harness checks every sum and interval. The probes change pacing and CPU demand. These results stay separate from the two release panels. No query time is adjusted or removed.

Times in ms. For a call, the fixed-work result is the median of 16 readings. The two probe columns compare the fastest and slowest call on this query. Thread time is guest CPU charged to the probe. Wall time includes waits. Rank correlations compare probe thread time to query wall time and to all guest user CPU during the query. They describe association only. A brief measurement before or after a query can miss a stall inside it.

| Query | Engine | Fast → slow | Query wall | Probe thread | Probe wall | ρ wall | ρ user |
|---|---|---|---:|---:|---:|---:|---:|
| Q5 distinct users | ZeroLang | B4 → B1 | 97.99 / 638.72 | 1.40 / 1.52 | 1.40 / 1.53 | +0.84 | +0.91 |
| Q5 distinct users | DuckDB | B1 → B5 | 289.37 / 1142.88 | 1.40 / 1.45 | 1.40 / 1.45 | +0.67 | +0.66 |
| Q6 distinct phrases | ZeroLang | B4 → A1 | 233.80 / 531.47 | 1.40 / 1.95 | 1.40 / 1.95 | +0.74 | +0.67 |
| Q6 distinct phrases | DuckDB | B1 → A5 | 349.57 / 1480.86 | 1.42 / 1.53 | 1.42 / 1.53 | +0.20 | +0.27 |
| Q13 phrase ranking | ZeroLang | B4 → A1 | 243.26 / 1839.04 | 1.41 / 1.58 | 1.41 / 1.58 | +0.48 | +0.54 |
| Q13 phrase ranking | DuckDB | A6 → B7 | 395.57 / 838.09 | 1.41 / 1.41 | 1.41 / 1.41 | +0.27 | +0.35 |
| Q21 URL contains | ZeroLang | A7 → A6 | 408.87 / 1592.39 | 1.40 / 1.70 | 1.40 / 1.70 | +0.72 | +0.61 |
| Q21 URL contains | DuckDB | B8 → A2 | 1266.16 / 5088.76 | 1.39 / 1.46 | 1.40 / 1.48 | +0.73 | +0.63 |
| Q9 distinct users by region | ZeroLang | B8 → A6 | 218.73 / 1328.99 | 1.41 / 1.56 | 1.41 / 1.56 | +0.43 | +0.46 |
| Q9 distinct users by region | DuckDB | B5 → B4 | 391.45 / 1425.87 | 1.40 / 1.61 | 1.41 / 1.61 | +0.86 | +0.86 |
| Q15 engine and phrase ranking | ZeroLang | B8 → A3 | 341.34 / 1112.94 | 1.39 / 1.46 | 1.40 / 1.46 | +0.65 | +0.60 |
| Q15 engine and phrase ranking | DuckDB | A1 → A4 | 589.57 / 1723.63 | 1.41 / 1.42 | 1.41 / 1.42 | +0.48 | +0.59 |

## Before and after

Rank correlations between each probe wave and the measured query time. The final column compares the two waves. Low agreement limits how much the short probes can explain about an individual call.

| Query | Engine | Before | After | Before vs after |
|---|---|---:|---:|---:|
| Q5 distinct users | ZeroLang | +0.54 | +0.64 | +0.35 |
| Q5 distinct users | DuckDB | +0.27 | +0.47 | -0.32 |
| Q6 distinct phrases | ZeroLang | +0.65 | +0.57 | +0.03 |
| Q6 distinct phrases | DuckDB | +0.23 | +0.12 | +0.38 |
| Q13 phrase ranking | ZeroLang | +0.28 | +0.37 | +0.09 |
| Q13 phrase ranking | DuckDB | +0.41 | -0.23 | +0.55 |
| Q21 URL contains | ZeroLang | +0.44 | +0.50 | +0.29 |
| Q21 URL contains | DuckDB | +0.26 | +0.69 | +0.05 |
| Q9 distinct users by region | ZeroLang | +0.19 | +0.34 | +0.01 |
| Q9 distinct users by region | DuckDB | +0.65 | +0.87 | +0.58 |
| Q15 engine and phrase ranking | ZeroLang | +0.74 | +0.46 | +0.46 |
| Q15 engine and phrase ranking | DuckDB | +0.08 | +0.21 | -0.32 |

[Paired measurements](work47-paired.csv) · [First order](work47-a-fixed.csv) · [Second order](work47-b-fixed.csv)
