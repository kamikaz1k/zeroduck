# Two consecutive lists of 18 queries with changing arguments

Each ZeroLang session receives a different argument list on every call. Files are reopened and all work is recomputed. The CLI reference starts v47 from scratch on every query. The fresh session releases every mapping used for query data. Keys retains record pages only. Small also retains and clears 16 MiB of slots, and All does the same with all 128 MiB. None reuse any previous result, input mapping or index entry. Only one ZeroLang reader is live at a time. This is a separate diagnostic on the local Apple guest.

There are six blocks per direction. Each engine runs two consecutive lists per block. Every engine occupies each seat exactly once and every ordered pair occurs once within blocks in each direction. Direction B reverses query order and seat sequence. DuckDB 2.0.1 stays open with eight threads throughout each direction and supplies the initial warmup answers. Every timed response is compared with these and the original release digests.

Each time includes sending the query, executing it and collecting output. The first call includes starting the ZeroLang reader. The session cleanup occurs before every reply. The final shutdown is charged to the second list in the pass totals. The per-query medians exclude that final shutdown. Only preparation of arguments and comparisons happen outside the timer.

## Cost of changing queries

Summed uses the ratio of summed medians. Geometric gives each paired query speedup equal weight. List speedups are medians of whole-list ratios in the same block and pass. Peak is the largest resident size observed after any reply. Zero for the CLI means the process has already exited.

| Reader | Summed ms | Summed vs DuckDB | Geometric vs DuckDB | List vs DuckDB | Lists ≥ 2× | List vs v47 | List vs fresh | Peak MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| duck | 7978.1 | 1.000× | 1.000× | 1.000× | 0/24 | 0.548× | 0.435× | 2032.7 |
| v47 | 4174.9 | 1.911× | 2.555× | 1.828× | 11/24 | 1.000× | 0.871× | 0.0 |
| channel-fresh | 3760.2 | 2.122× | 2.818× | 2.300× | 13/24 | 1.149× | 1.000× | 0.1 |
| channel-keys | 3944.8 | 2.022× | 1.619× | 2.052× | 13/24 | 1.099× | 0.924× | 510.5 |
| channel-small | 4079.2 | 1.956× | 1.581× | 2.060× | 14/24 | 0.936× | 0.872× | 526.5 |
| channel-all | 4204.1 | 1.898× | 1.496× | 1.927× | 11/24 | 1.092× | 0.804× | 638.6 |

## Does the benefit survive the first list?

List A and B compare whole lists to the fresh session in each direction. The first and second columns compare the corresponding lists to DuckDB. The final column measures a complete two-list block, including shutdown.

| Reader | List A | List B | First vs DuckDB | Second vs DuckDB | Stop ms | Both vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|
| v47 | 0.888× | 0.818× | 1.959× | 1.716× | 0.00 | 1.846× |
| channel-fresh | 1.000× | 1.000× | 2.377× | 1.965× | 0.21 | 2.199× |
| channel-keys | 0.829× | 0.967× | 2.249× | 1.941× | 15.98 | 2.418× |
| channel-small | 0.943× | 0.841× | 2.157× | 1.914× | 17.67 | 1.700× |
| channel-all | 0.963× | 0.710× | 2.013× | 1.821× | 23.37 | 1.929× |

## Same calls, different subsets

Ratios of summed medians for the two familiar subsets and for the six reports including Q6, Q13, Q14, Q15, Q37 and Q38.

| Reader | Core 14 | Additional 4 | Six reports |
|---|---:|---:|---:|
| v47 | 1.931× | 1.882× | 1.873× |
| channel-fresh | 2.269× | 1.929× | 1.947× |
| channel-keys | 1.940× | 2.163× | 2.207× |
| channel-small | 1.764× | 2.346× | 2.254× |
| channel-all | 1.748× | 2.184× | 2.150× |

## Query medians in milliseconds

| Query | DuckDB | v47 | Fresh | Keys | Small | All |
|---|---:|---:|---:|---:|---:|---:|
| NYC taxi | 78.74 | 52.67 | 35.04 | 63.49 | 60.36 | 74.12 |
| Hits regions | 15.69 | 9.93 | 7.86 | 34.38 | 35.07 | 43.52 |
| SF10 lineitem | 247.97 | 143.52 | 112.93 | 168.19 | 142.49 | 174.82 |
| Q2 count | 44.58 | 5.88 | 4.89 | 30.18 | 31.48 | 38.70 |
| Q8 grouped count | 48.43 | 4.34 | 3.84 | 30.10 | 29.99 | 40.52 |
| URL nonempty | 103.36 | 29.60 | 28.19 | 63.80 | 72.54 | 57.61 |
| Title nonempty | 159.50 | 80.15 | 59.80 | 99.92 | 104.60 | 98.68 |
| Model nonempty | 8.87 | 2.17 | 1.54 | 29.28 | 30.70 | 40.36 |
| Q37 URL ranking | 88.05 | 40.91 | 34.38 | 36.76 | 37.82 | 39.42 |
| Q38 Title ranking | 44.14 | 17.07 | 15.88 | 16.29 | 17.52 | 17.59 |
| Q5 distinct users | 424.37 | 163.48 | 147.69 | 160.73 | 208.63 | 220.34 |
| Q6 distinct phrases | 525.17 | 358.76 | 308.95 | 252.87 | 291.86 | 287.89 |
| Q13 phrase ranking | 636.84 | 370.24 | 359.77 | 342.75 | 387.17 | 350.62 |
| Q21 URL contains | 2402.16 | 1221.86 | 1006.54 | 1159.53 | 1285.93 | 1277.76 |
| Q9 distinct users by region | 647.67 | 447.60 | 419.30 | 386.14 | 403.17 | 346.00 |
| Q11 distinct users by model | 189.44 | 87.29 | 79.92 | 84.73 | 73.92 | 114.02 |
| Q14 distinct users by phrase | 1508.66 | 621.13 | 620.87 | 547.27 | 456.80 | 533.48 |
| Q15 engine and phrase ranking | 804.51 | 518.24 | 512.77 | 438.35 | 409.19 | 448.64 |

## Cost of retained memory

Each row gives total guest page faults, kernel milliseconds and disk reads in MiB per complete list, then the peak reader RSS after any response in the list. These are medians of the same 24 lists. Resource counters cover the guest and can lag. Physical disk activity on the Mac may differ.

| Reader | Guest faults | Kernel ms | Reads MiB | Retained MiB |
|---|---:|---:|---:|---:|
| duck | 1,167,237 | 18,010 | 3,280.8 | 1848.0 |
| v47 | 1,329,156 | 6,568 | 1,740.0 | 0.0 |
| channel-fresh | 1,323,503 | 6,159 | 1,800.2 | 0.1 |
| channel-keys | 1,064,155 | 5,778 | 1,656.3 | 510.5 |
| channel-small | 1,041,070 | 6,309 | 1,726.4 | 526.5 |
| channel-all | 935,678 | 6,380 | 1,999.2 | 638.5 |

[Order A](mixed47-a.csv) · [Order B](mixed47-b.csv)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [mixed47-a-load](mixed47-a-load.csv) | 934 | 1,022 | 74,416 | 75 | 494,556 | 489,860 | [Before](mixed47-a-load-start.txt) · [After](mixed47-a-load-end.txt) |
| [mixed47-b-load](mixed47-b-load.csv) | 1,085 | 1,072 | 37,625 | 85 | 592,101 | 583,688 | [Before](mixed47-b-load-start.txt) · [After](mixed47-b-load-end.txt) |
