# Two consecutive lists of 5 queries with changing arguments

Each ZeroLang session receives a different argument list on every call. Files are reopened and all work is recomputed. The CLI reference starts v47 from scratch on every query. The fresh session releases every mapping used for query data. Keys retains record pages only. Small also retains and clears 16 MiB of slots, and All does the same with all 128 MiB. None reuse any previous result, input mapping or index entry. Only one ZeroLang reader is live at a time. This is a separate diagnostic on the local Apple guest.

There are six blocks per direction. Each engine runs two consecutive lists per block. Every engine occupies each seat exactly once and every ordered pair occurs once within blocks in each direction. Direction B reverses query order and seat sequence. DuckDB 2.0.1 stays open with eight threads throughout each direction and supplies the initial warmup answers. Every timed response is compared with these and the original release digests.

Each time includes sending the query, executing it and collecting output. The first call includes starting the ZeroLang reader. The session cleanup occurs before every reply. The final shutdown is charged to the second list in the pass totals. The per-query medians exclude that final shutdown. Only preparation of arguments and comparisons happen outside the timer.

## Cost of changing queries

Summed uses the ratio of summed medians. Geometric gives each paired query speedup equal weight. List speedups are medians of whole-list ratios in the same block and pass. Peak is the largest resident size observed after any reply. Zero for the CLI means the process has already exited.

| Reader | Summed ms | Summed vs DuckDB | Geometric vs DuckDB | List vs DuckDB | Lists ≥ 2× | List vs v47 | List vs fresh | Peak MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| duck | 252.7 | 1.000× | 1.000× | 1.000× | 0/24 | 0.370× | 0.375× | 750.7 |
| v47 | 91.2 | 2.771× | 3.266× | 2.705× | 22/24 | 1.000× | 1.010× | 0.0 |
| channel-fresh | 92.4 | 2.734× | 3.247× | 2.664× | 24/24 | 0.990× | 1.000× | 0.1 |
| channel-keys | 97.1 | 2.601× | 3.103× | 2.484× | 21/24 | 0.952× | 0.952× | 0.1 |
| channel-small | 96.5 | 2.619× | 3.179× | 2.613× | 19/24 | 0.966× | 0.969× | 0.1 |
| channel-all | 93.0 | 2.716× | 3.188× | 2.589× | 22/24 | 0.978× | 0.987× | 0.1 |

## Does the benefit survive the first list?

List A and B compare whole lists to the fresh session in each direction. The first and second columns compare the corresponding lists to DuckDB. The final column measures a complete two-list block, including shutdown.

| Reader | List A | List B | First vs DuckDB | Second vs DuckDB | Stop ms | Both vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|
| v47 | 1.023× | 1.008× | 2.893× | 2.579× | 0.00 | 2.735× |
| channel-fresh | 1.000× | 1.000× | 2.852× | 2.606× | 0.20 | 2.841× |
| channel-keys | 0.942× | 0.970× | 2.673× | 2.399× | 0.19 | 2.538× |
| channel-small | 0.959× | 0.998× | 2.739× | 2.484× | 0.22 | 2.561× |
| channel-all | 0.950× | 0.990× | 2.946× | 2.388× | 0.18 | 2.590× |

## Query medians in milliseconds

| Query | DuckDB | v47 | Fresh | Keys | Small | All |
|---|---:|---:|---:|---:|---:|---:|
| NYC taxi | 33.95 | 11.05 | 10.86 | 11.90 | 11.94 | 11.28 |
| Title nonempty | 91.73 | 36.94 | 36.77 | 39.44 | 39.41 | 37.14 |
| Q8 grouped count | 32.13 | 3.34 | 3.28 | 3.53 | 3.36 | 3.38 |
| Q37 URL ranking | 59.09 | 26.72 | 28.02 | 28.61 | 28.48 | 27.95 |
| Q38 Title ranking | 35.76 | 13.12 | 13.50 | 13.65 | 13.28 | 13.25 |

## Cost of retained memory

Each row gives total guest page faults, kernel milliseconds and disk reads in MiB per complete list, then the peak reader RSS after any response in the list. These are medians of the same 24 lists. Resource counters cover the guest and can lag. Physical disk activity on the Mac may differ.

| Reader | Guest faults | Kernel ms | Reads MiB | Retained MiB |
|---|---:|---:|---:|---:|
| duck | 65,931 | 327 | 0.0 | 625.6 |
| v47 | 53,620 | 99 | 0.0 | 0.0 |
| channel-fresh | 52,720 | 112 | 0.0 | 0.1 |
| channel-keys | 52,702 | 109 | 0.0 | 0.1 |
| channel-small | 52,706 | 108 | 0.0 | 0.1 |
| channel-all | 52,666 | 107 | 0.0 | 0.1 |

[Order A](mixedpilot47-a.csv) · [Order B](mixedpilot47-b.csv)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [mixedpilot47-a-load](mixedpilot47-a-load.csv) | 3 | 0 | 1,041 | 2 | 7,828 | 7,136 | [Before](mixedpilot47-a-load-start.txt) · [After](mixedpilot47-a-load-end.txt) |
| [mixedpilot47-b-load](mixedpilot47-b-load.csv) | 1 | 0 | 437 | 2 | 8,421 | 8,500 | [Before](mixedpilot47-b-load-start.txt) · [After](mixedpilot47-b-load-end.txt) |
