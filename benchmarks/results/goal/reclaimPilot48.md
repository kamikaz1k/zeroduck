# Reclaiming byte-key storage between different queries

The Apple guest ran 5 queries per pass and 24 passes per engine. One block contains two consecutive passes per reader, using a new session at the start of each pair. Each of six blocks per direction assigns a different seat to each reader. Every ordered pair occurs exactly once within those blocks. B reverses the query list and the seat pattern. A single eight-thread DuckDB runs throughout each direction. Its warmup answers match the archived results. Every timed row is checked.

The CLI reader starts afresh on every call. The four channel variants use separate coordinators and the same v47 query code. Fresh uses new mappings. Keys retains previously allocated record pages. Free offers the same pages for reclamation with MADV_FREE. Hard immediately discards them with MADV_DONTNEED. All variants discard slots and rankings, open the inputs and compute the result anew. The two retained variants are for one trusted client.

Elapsed times include setup, execution, output and cleanup. Session shutdown is charged to the final query of the second pass. Summed time uses independent medians by query. Pass ratios use the totals for each round. Gap is time above half the DuckDB sum. A positive saving vs Fresh favors the indicated reader. Each two-pass session counts once in the session comparison.

| Order | Reader | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× | Session vs Fresh | Session saving ms | Sessions won |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | v47 | 2.133× | 1.295× | 304.60 | 394.39 | +107.40 | 1.274× | 1/12 | 0.918× | -53.98 | 0/6 |
| A | channel-fresh | 2.318× | 1.447× | 272.63 | 394.39 | +75.43 | 1.458× | 1/12 | 1.000× | +0.00 | 0/6 |
| A | channel-keys | 1.790× | 1.439× | 274.12 | 394.39 | +76.92 | 1.527× | 0/12 | 1.030× | +14.12 | 3/6 |
| A | channel-free | 1.431× | 1.187× | 332.18 | 394.39 | +134.98 | 1.140× | 0/12 | 0.811× | -134.75 | 2/6 |
| A | channel-hard | 2.103× | 1.346× | 292.96 | 394.39 | +95.76 | 1.350× | 1/12 | 1.063× | +33.58 | 3/6 |
| B | v47 | 2.079× | 1.482× | 273.36 | 404.99 | +70.87 | 1.336× | 1/12 | 0.980× | -31.99 | 3/6 |
| B | channel-fresh | 2.108× | 1.385× | 292.50 | 404.99 | +90.00 | 1.520× | 1/12 | 1.000× | +0.00 | 0/6 |
| B | channel-keys | 1.267× | 1.367× | 296.20 | 404.99 | +93.71 | 1.347× | 1/12 | 0.881× | -81.67 | 1/6 |
| B | channel-free | 1.139× | 0.961× | 421.56 | 404.99 | +219.06 | 1.014× | 1/12 | 0.726× | -263.85 | 0/6 |
| B | channel-hard | 1.945× | 1.383× | 292.84 | 404.99 | +90.35 | 1.400× | 1/12 | 0.929× | -42.67 | 2/6 |
| Both | v47 | 2.094× | 1.417× | 287.91 | 408.07 | +83.87 | 1.303× | 2/24 | 0.918× | -53.98 | 3/12 |
| Both | channel-fresh | 2.124× | 1.471× | 277.32 | 408.07 | +73.29 | 1.482× | 2/24 | 1.000× | +0.00 | 0/12 |
| Both | channel-keys | 1.687× | 1.409× | 289.72 | 408.07 | +85.68 | 1.469× | 1/24 | 0.974× | -15.36 | 4/12 |
| Both | channel-free | 1.266× | 1.187× | 343.79 | 408.07 | +139.75 | 1.090× | 1/24 | 0.808× | -173.59 | 2/12 |
| Both | channel-hard | 1.907× | 1.405× | 290.53 | 408.07 | +86.50 | 1.400× | 2/24 | 0.962× | -21.25 | 5/12 |

## Memory and CPU per pass

RSS is the median of the largest reader RSS after a reply in each pass. Reclaimable pages can still count. A CLI reader has already exited. CPU, system time, read bytes and faults include the guest cgroup during calls. They omit final shutdown. A dash in the last column means the process continues or already exited.

| Reader | Pass | Total ms | Median vs DuckDB | CPU ms | System ms | Reads MiB | Faults | RSS MiB | Exit ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| duck | 1 | 450.01 | 1.000× | 2876.6 | 447.9 | 0.0 | 154,934 | 851.3 | — |
| duck | 2 | 398.80 | 1.000× | 2541.5 | 313.4 | 0.0 | 65,212 | 892.3 | — |
| v47 | 1 | 286.30 | 1.517× | 1743.6 | 530.4 | 0.0 | 316,080 | — | — |
| v47 | 2 | 307.49 | 1.277× | 1904.7 | 650.0 | 0.0 | 316,139 | — | — |
| channel-fresh | 1 | 297.88 | 1.552× | 1743.7 | 460.4 | 0.0 | 315,392 | 0.1 | — |
| channel-fresh | 2 | 274.41 | 1.482× | 1650.9 | 413.2 | 0.0 | 315,366 | 0.1 | 0.17 |
| channel-keys | 1 | 283.12 | 1.598× | 1754.2 | 496.9 | 0.0 | 227,992 | 341.2 | — |
| channel-keys | 2 | 284.75 | 1.308× | 1715.9 | 466.5 | 0.0 | 181,896 | 341.3 | 11.51 |
| channel-free | 1 | 328.04 | 1.299× | 2055.5 | 700.9 | 0.0 | 315,177 | 341.2 | — |
| channel-free | 2 | 422.96 | 0.946× | 2626.3 | 1128.5 | 0.0 | 315,028 | 341.2 | 10.51 |
| channel-hard | 1 | 293.82 | 1.465× | 1727.6 | 485.4 | 0.0 | 315,497 | 0.1 | — |
| channel-hard | 2 | 314.07 | 1.253× | 1890.3 | 479.3 | 0.0 | 314,984 | 0.1 | 0.25 |

## Per-query medians in milliseconds

| Query | duck | v47 | channel-fresh | channel-keys | channel-free | channel-hard |
|---|---:|---:|---:|---:|---:|---:|
| Distinct campaigns | 8.64 | 1.95 | 2.05 | 2.35 | 3.34 | 2.04 |
| Distinct original URLs | 107.15 | 78.50 | 75.51 | 64.89 | 93.75 | 78.62 |
| Original URL and search engine | 115.09 | 110.72 | 100.98 | 101.98 | 118.88 | 106.23 |
| Original URL starts with https:// | 27.04 | 5.83 | 5.32 | 24.35 | 25.39 | 7.31 |
| Distinct titles | 150.15 | 90.90 | 93.46 | 96.14 | 102.43 | 96.33 |

[Drivers](reclaimPilot48-drivers.sha256) · [Evidence](reclaimPilot48-evidence.sha256)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [reclaimPilot48-a-load](reclaimPilot48-a-load.csv) | 18 | 0 | 804 | 5 | 15,968 | 14,610 | [Before](reclaimPilot48-a-load-start.txt) · [After](reclaimPilot48-a-load-end.txt) |
| [reclaimPilot48-b-load](reclaimPilot48-b-load.csv) | 31 | 0 | 522 | 4 | 21,750 | 22,244 | [Before](reclaimPilot48-b-load-start.txt) · [After](reclaimPilot48-b-load-end.txt) |
