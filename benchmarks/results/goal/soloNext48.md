# Complete list per engine · direct-index-next · 18 queries

Each engine visits every query once before switching. 16 measured rounds per query, plus one warmup list per engine in each direction. The first engine alternates by round. The second campaign reverses query order. One DuckDB 2.0.1 process stays open per direction, with eight threads. Each ZeroLang call starts a new process with the same CPU budget. Times include output. Query setup and validation are outside the timer. Every result matches the original 18-query run. The guest keeps its page cache between queries and sweeps. Disk reads are allowed. This test is separate from the published back-to-back comparisons.

Each summed speedup uses a sum of per-query medians. The sweep column instead gives the median of the complete time ratios for corresponding passes. A positive gap is the time ZeroLang must save to take half of DuckDB’s summed time. The 14 and four are subsets of the same passes.

| Direction | Queries | Geometric | ZeroLang ms | DuckDB ms | Summed | Gap ms | Sweep | Sweeps ≥ 2× |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Forward | All | 2.45× | 4612.90 | 9044.37 | 1.96× | +90.72 | 2.34× | 5/8 |
| Forward | Original 14 | 2.60× | 2847.84 | 5559.42 | 1.95× | +68.13 | 2.14× | 5/8 |
| Forward | Added four | 2.01× | 1765.06 | 3484.95 | 1.97× | +22.59 | 2.08× | 5/8 |
| Reverse | All | 2.69× | 3299.91 | 7659.50 | 2.32× | -529.84 | 2.17× | 5/8 |
| Reverse | Original 14 | 2.80× | 1993.30 | 4884.44 | 2.45× | -448.92 | 2.48× | 6/8 |
| Reverse | Added four | 2.34× | 1306.61 | 2775.06 | 2.12× | -80.92 | 1.82× | 4/8 |
| Both | All | 2.57× | 3841.85 | 8159.19 | 2.12× | -237.75 | 2.29× | 10/16 |
| Both | Original 14 | 2.71× | 2322.63 | 5202.59 | 2.24× | -278.67 | 2.33× | 11/16 |
| Both | Added four | 2.14× | 1519.22 | 2956.60 | 1.95× | +40.92 | 2.05× | 9/16 |

## Paired queries

Engine medians in milliseconds. Speedups are medians of per-round DuckDB / ZeroLang times. The remaining columns give median whole-guest CPU time in milliseconds and the number of calls reporting block reads, ZeroLang first. Guest reads can hit the host cache.

| Query | ZeroLang | DuckDB | Forward | Reverse | All | CPU | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 54.79 | 107.49 | 1.58× | 2.54× | 1.80× | 144.9 / 527.2 | 14 / 15 |
| Hits regions | 9.24 | 16.16 | 1.68× | 2.16× | 2.16× | 39.6 / 84.7 | 14 / 15 |
| SF10 lineitem | 147.52 | 259.97 | 1.39× | 2.17× | 1.58× | 693.6 / 1866.9 | 16 / 16 |
| Q2 count | 6.90 | 46.13 | 11.47× | 7.12× | 8.88× | 34.0 / 284.3 | 9 / 7 |
| Q8 grouped count | 4.59 | 51.20 | 11.70× | 8.91× | 11.09× | 26.6 / 292.6 | 8 / 9 |
| URL nonempty | 43.64 | 101.05 | 2.60× | 3.70× | 3.03× | 96.8 / 604.9 | 16 / 16 |
| Title nonempty | 94.20 | 132.03 | 1.19× | 1.93× | 1.56× | 457.4 / 862.4 | 15 / 16 |
| Model nonempty | 2.18 | 6.24 | 3.69× | 2.87× | 2.94× | 6.9 / 24.4 | 13 / 8 |
| Q37 URL ranking | 43.05 | 75.67 | 2.18× | 1.55× | 1.77× | 214.2 / 291.8 | 11 / 11 |
| Q38 Title ranking | 21.17 | 42.54 | 2.07× | 2.65× | 2.57× | 82.9 / 189.3 | 14 / 15 |
| Q5 distinct users | 170.96 | 421.96 | 2.22× | 2.66× | 2.66× | 1166.8 / 3194.2 | 10 / 8 |
| Q6 distinct phrases | 308.45 | 676.89 | 2.33× | 1.86× | 2.03× | 2251.1 / 4895.3 | 10 / 3 |
| Q13 phrase ranking | 340.00 | 677.24 | 2.30× | 1.78× | 2.09× | 2475.5 / 5110.4 | 9 / 5 |
| Q21 URL contains | 1075.93 | 2588.01 | 2.10× | 3.28× | 2.71× | 5605.5 / 19688.5 | 16 / 16 |
| Q9 distinct users by region | 366.80 | 657.10 | 1.78× | 2.32× | 2.06× | 2093.7 / 4978.0 | 16 / 16 |
| Q11 distinct users by model | 70.84 | 194.59 | 2.74× | 2.99× | 2.77× | 414.6 / 1446.8 | 16 / 16 |
| Q14 distinct users by phrase | 475.91 | 1373.47 | 2.98× | 2.53× | 2.67× | 3293.4 / 10698.9 | 10 / 16 |
| Q15 engine and phrase ranking | 605.66 | 731.44 | 1.13× | 1.69× | 1.37× | 4019.6 / 5549.9 | 16 / 16 |

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [soloNext48-a-load](soloNext48-a-load.csv) | 126 | 0 | 22,302 | 25 | 200,092 | 199,948 | [Before](soloNext48-a-load-start.txt) · [After](soloNext48-a-load-end.txt) |
| [soloNext48-b-load](soloNext48-b-load.csv) | 45 | 0 | 17,658 | 22 | 124,432 | 120,649 | [Before](soloNext48-b-load-start.txt) · [After](soloNext48-b-load-end.txt) |

[soloNext48-a](soloNext48-a.csv) · [soloNext48-b](soloNext48-b.csv)
