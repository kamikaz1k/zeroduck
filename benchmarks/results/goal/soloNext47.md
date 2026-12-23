# Complete list per engine · v47 · 18 queries

Each engine visits every query once before switching. 16 measured rounds per query, plus one warmup list per engine in each direction. The first engine alternates by round. The second campaign reverses query order. One DuckDB 2.0.1 process stays open per direction, with eight threads. Each ZeroLang call starts a new process with the same CPU budget. Times include output. Query setup and validation are outside the timer. Every result matches the original 18-query run. The guest keeps its page cache between queries and sweeps. Disk reads are allowed. This test is separate from the published back-to-back comparisons.

Each summed speedup uses a sum of per-query medians. The sweep column instead gives the median of the complete time ratios for corresponding passes. A positive gap is the time ZeroLang must save to take half of DuckDB’s summed time. The 14 and four are subsets of the same passes.

| Direction | Queries | Geometric | ZeroLang ms | DuckDB ms | Summed | Gap ms | Sweep | Sweeps ≥ 2× |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Forward | All | 2.32× | 4089.74 | 8709.72 | 2.13× | -265.12 | 1.86× | 4/8 |
| Forward | Original 14 | 2.32× | 2475.23 | 4840.37 | 1.96× | +55.05 | 1.95× | 4/8 |
| Forward | Added four | 2.34× | 1614.51 | 3869.35 | 2.40× | -320.16 | 2.22× | 4/8 |
| Reverse | All | 2.59× | 3773.85 | 7291.25 | 1.93× | +128.22 | 1.92× | 4/8 |
| Reverse | Original 14 | 2.87× | 2217.49 | 4859.57 | 2.19× | -212.29 | 2.18× | 4/8 |
| Reverse | Added four | 1.80× | 1556.36 | 2431.69 | 1.56× | +340.51 | 1.64× | 1/8 |
| Both | All | 2.45× | 3854.30 | 7731.79 | 2.01× | -11.60 | 1.88× | 8/16 |
| Both | Original 14 | 2.61× | 2294.40 | 4802.37 | 2.09× | -106.78 | 1.95× | 8/16 |
| Both | Added four | 1.97× | 1559.89 | 2929.41 | 1.88× | +95.19 | 1.73× | 5/16 |

## Paired queries

Engine medians in milliseconds. Speedups are medians of per-round DuckDB / ZeroLang times. The remaining columns give median whole-guest CPU time in milliseconds and the number of calls reporting block reads, ZeroLang first. Guest reads can hit the host cache.

| Query | ZeroLang | DuckDB | Forward | Reverse | All | CPU | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 45.31 | 82.84 | 1.73× | 2.77× | 2.16× | 123.5 / 503.1 | 14 / 16 |
| Hits regions | 8.96 | 15.35 | 1.43× | 2.34× | 1.71× | 36.6 / 82.4 | 14 / 16 |
| SF10 lineitem | 146.80 | 228.12 | 1.42× | 1.67× | 1.58× | 547.3 / 1632.4 | 14 / 16 |
| Q2 count | 7.08 | 40.89 | 8.08× | 7.88× | 7.88× | 32.4 / 255.5 | 8 / 8 |
| Q8 grouped count | 4.93 | 52.37 | 10.42× | 12.94× | 11.91× | 26.9 / 313.8 | 7 / 7 |
| URL nonempty | 60.50 | 127.73 | 2.55× | 2.23× | 2.44× | 113.8 / 754.9 | 16 / 16 |
| Title nonempty | 106.75 | 154.70 | 1.22× | 2.06× | 1.66× | 452.5 / 965.4 | 16 / 16 |
| Model nonempty | 2.01 | 6.15 | 3.05× | 3.68× | 3.16× | 6.0 / 26.3 | 15 / 11 |
| Q37 URL ranking | 36.87 | 76.45 | 1.70× | 2.55× | 2.20× | 177.9 / 311.8 | 13 / 11 |
| Q38 Title ranking | 18.20 | 52.15 | 2.16× | 3.31× | 2.90× | 84.2 / 215.8 | 15 / 15 |
| Q5 distinct users | 194.01 | 462.00 | 2.56× | 3.03× | 3.03× | 1213.7 / 3502.8 | 9 / 9 |
| Q6 distinct phrases | 354.91 | 582.87 | 1.27× | 1.71× | 1.41× | 2500.3 / 4311.6 | 12 / 4 |
| Q13 phrase ranking | 339.76 | 644.20 | 1.82× | 1.44× | 1.58× | 2414.2 / 4906.4 | 11 / 8 |
| Q21 URL contains | 968.32 | 2276.57 | 2.19× | 2.22× | 2.22× | 5350.7 / 17678.8 | 16 / 16 |
| Q9 distinct users by region | 357.30 | 708.47 | 1.92× | 1.82× | 1.82× | 2254.8 / 5334.9 | 15 / 16 |
| Q11 distinct users by model | 77.21 | 208.34 | 3.43× | 2.58× | 2.87× | 445.8 / 1521.3 | 16 / 16 |
| Q14 distinct users by phrase | 641.82 | 1283.02 | 2.89× | 1.58× | 1.86× | 4535.8 / 9944.1 | 10 / 16 |
| Q15 engine and phrase ranking | 483.56 | 729.59 | 1.56× | 1.41× | 1.56× | 3397.2 / 5604.9 | 16 / 16 |

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [soloNext47-a-load](soloNext47-a-load.csv) | 59 | 108 | 21,032 | 26 | 169,675 | 168,920 | [Before](soloNext47-a-load-start.txt) · [After](soloNext47-a-load-end.txt) |
| [soloNext47-b-load](soloNext47-b-load.csv) | 61 | 0 | 20,816 | 21 | 134,106 | 131,881 | [Before](soloNext47-b-load-start.txt) · [After](soloNext47-b-load-end.txt) |

[soloNext47-a](soloNext47-a.csv) · [soloNext47-b](soloNext47-b.csv)
