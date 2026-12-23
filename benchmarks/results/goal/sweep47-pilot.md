# Complete list per engine · v47 · 4 queries

Each engine visits every query once before switching. 4 measured rounds per query, plus one warmup list per engine in each direction. The first engine alternates by round. The second campaign reverses query order. One DuckDB 2.0.1 process stays open per direction, with eight threads. Each ZeroLang call starts a new process with the same CPU budget. Times include output. Query setup and validation are outside the timer. Every result matches the original 18-query run. The guest keeps its page cache between queries and sweeps. Disk reads are allowed. This test is separate from the published back-to-back comparisons.

Each summed speedup uses a sum of per-query medians. The sweep column instead gives the median of the complete time ratios for corresponding passes. A positive gap is the time ZeroLang must save to take half of DuckDB’s summed time. The 14 and four are subsets of the same passes.

| Direction | Queries | Geometric | ZeroLang ms | DuckDB ms | Summed | Gap ms | Sweep | Sweeps ≥ 2× |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Forward | All | 2.55× | 168.20 | 400.04 | 2.38× | -31.81 | 2.65× | 1/2 |
| Reverse | All | 3.55× | 84.78 | 256.34 | 3.02× | -43.40 | 3.02× | 2/2 |
| Both | All | 3.42× | 105.43 | 325.68 | 3.09× | -57.41 | 3.02× | 3/4 |

## Paired queries

Engine medians in milliseconds. Speedups are medians of per-round DuckDB / ZeroLang times. The remaining columns give median whole-guest CPU time in milliseconds and the number of calls reporting block reads, ZeroLang first. Guest reads can hit the host cache.

| Query | ZeroLang | DuckDB | Forward | Reverse | All | CPU | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 19.87 | 32.66 | 1.50× | 2.55× | 2.27× | 145.8 / 240.3 | 0 / 0 |
| Q8 grouped count | 5.16 | 35.73 | 5.27× | 7.99× | 7.83× | 33.7 / 220.7 | 0 / 0 |
| Q38 Title ranking | 13.65 | 35.97 | 1.53× | 2.79× | 2.63× | 62.4 / 162.0 | 0 / 0 |
| Q11 distinct users by model | 66.75 | 221.32 | 3.47× | 2.79× | 2.92× | 490.4 / 1517.2 | 0 / 0 |

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [sweep47-pilot-a-load](sweep47-pilot-a-load.csv) | 1 | 0 | 553 | 1 | 3,245 | 2,511 | [Before](sweep47-pilot-a-load-start.txt) · [After](sweep47-pilot-a-load-end.txt) |
| [sweep47-pilot-b-load](sweep47-pilot-b-load.csv) | 0 | 0 | 63 | 1 | 400 | 1,773 | [Before](sweep47-pilot-b-load-start.txt) · [After](sweep47-pilot-b-load-end.txt) |

[sweep47-pilot-a](sweep47-pilot-a.csv) · [sweep47-pilot-b](sweep47-pilot-b.csv)
