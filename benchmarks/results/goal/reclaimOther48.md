# Reclaiming byte-key storage between different queries

The Apple guest ran 14 queries per pass and 24 passes per engine. One block contains two consecutive passes per reader, using a new session at the start of each pair. Each of six blocks per direction assigns a different seat to each reader. Every ordered pair occurs exactly once within those blocks. B reverses the query list and the seat pattern. A single eight-thread DuckDB runs throughout each direction. Its warmup answers match the archived results. Every timed row is checked.

The CLI reader starts afresh on every call. The four channel variants use separate coordinators and the same v47 query code. Fresh uses new mappings. Keys retains previously allocated record pages. Free offers the same pages for reclamation with MADV_FREE. Hard immediately discards them with MADV_DONTNEED. All variants discard slots and rankings, open the inputs and compute the result anew. The two retained variants are for one trusted client.

Elapsed times include setup, execution, output and cleanup. Session shutdown is charged to the final query of the second pass. Summed time uses independent medians by query. Pass ratios use the totals for each round. Gap is time above half the DuckDB sum. A positive saving vs Fresh favors the indicated reader. Each two-pass session counts once in the session comparison.

| Order | Reader | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× | Session vs Fresh | Session saving ms | Sessions won |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | v47 | 2.028× | 1.769× | 599.05 | 1059.46 | +69.32 | 1.794× | 4/12 | 1.086× | +89.37 | 3/6 |
| A | channel-fresh | 1.918× | 1.646× | 643.78 | 1059.46 | +114.05 | 1.712× | 4/12 | 1.000× | +0.00 | 0/6 |
| A | channel-keys | 1.851× | 1.825× | 580.52 | 1059.46 | +50.79 | 1.722× | 4/12 | 1.292× | +335.84 | 5/6 |
| A | channel-free | 1.551× | 1.466× | 722.67 | 1059.46 | +192.94 | 1.517× | 4/12 | 0.795× | -383.83 | 2/6 |
| A | channel-hard | 1.933× | 1.794× | 590.53 | 1059.46 | +60.80 | 1.853× | 5/12 | 1.147× | +195.73 | 5/6 |
| B | v47 | 1.921× | 1.720× | 607.02 | 1043.90 | +85.07 | 1.636× | 3/12 | 0.911× | -129.09 | 2/6 |
| B | channel-fresh | 1.996× | 1.812× | 576.00 | 1043.90 | +54.04 | 1.796× | 4/12 | 1.000× | +0.00 | 0/6 |
| B | channel-keys | 1.955× | 1.959× | 532.88 | 1043.90 | +10.93 | 1.834× | 3/12 | 1.144× | +148.54 | 4/6 |
| B | channel-free | 1.755× | 1.668× | 625.79 | 1043.90 | +103.84 | 1.569× | 4/12 | 0.990× | -11.34 | 3/6 |
| B | channel-hard | 2.101× | 1.950× | 535.43 | 1043.90 | +13.48 | 1.927× | 5/12 | 1.111× | +123.65 | 4/6 |
| Both | v47 | 1.957× | 1.733× | 601.78 | 1042.82 | +80.37 | 1.732× | 7/24 | 0.968× | -44.95 | 5/12 |
| Both | channel-fresh | 1.929× | 1.706× | 611.17 | 1042.82 | +89.75 | 1.796× | 8/24 | 1.000× | +0.00 | 0/12 |
| Both | channel-keys | 1.848× | 1.842× | 566.27 | 1042.82 | +44.86 | 1.775× | 7/24 | 1.218× | +260.81 | 9/12 |
| Both | channel-free | 1.592× | 1.589× | 656.47 | 1042.82 | +135.06 | 1.557× | 8/24 | 0.964× | -44.08 | 5/12 |
| Both | channel-hard | 1.999× | 1.871× | 557.23 | 1042.82 | +35.82 | 1.874× | 10/24 | 1.132× | +158.49 | 9/12 |

## Memory and CPU per pass

RSS is the median of the largest reader RSS after a reply in each pass. Reclaimable pages can still count. A CLI reader has already exited. CPU, system time, read bytes and faults include the guest cgroup during calls. They omit final shutdown. A dash in the last column means the process continues or already exited.

| Reader | Pass | Total ms | Median vs DuckDB | CPU ms | System ms | Reads MiB | Faults | RSS MiB | Exit ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| duck | 1 | 1250.00 | 1.000× | 8336.6 | 1232.7 | 0.0 | 281,589 | 1128.1 | — |
| duck | 2 | 988.09 | 1.000× | 6612.5 | 706.4 | 0.0 | 198,872 | 1128.7 | — |
| v47 | 1 | 667.35 | 1.843× | 4102.4 | 1147.3 | 0.0 | 549,858 | — | — |
| v47 | 2 | 619.17 | 1.674× | 3851.6 | 875.5 | 0.0 | 549,990 | — | — |
| channel-fresh | 1 | 697.59 | 1.865× | 4426.6 | 1301.3 | 0.0 | 547,841 | 0.1 | — |
| channel-fresh | 2 | 602.12 | 1.676× | 3667.9 | 801.3 | 0.0 | 547,566 | 0.1 | 0.16 |
| channel-keys | 1 | 580.59 | 2.193× | 3546.4 | 678.0 | 0.0 | 368,176 | 341.2 | — |
| channel-keys | 2 | 606.88 | 1.697× | 3772.2 | 874.8 | 0.0 | 367,834 | 341.3 | 10.54 |
| channel-free | 1 | 649.30 | 1.936× | 3898.8 | 1068.8 | 0.0 | 547,411 | 341.2 | — |
| channel-free | 2 | 742.80 | 1.480× | 4604.4 | 1362.4 | 0.0 | 546,990 | 341.2 | 10.94 |
| channel-hard | 1 | 592.47 | 2.043× | 3586.8 | 865.7 | 0.0 | 547,680 | 0.1 | — |
| channel-hard | 2 | 562.03 | 1.691× | 3456.8 | 801.6 | 0.0 | 547,313 | 0.1 | 0.28 |

## Per-query medians in milliseconds

| Query | duck | v47 | channel-fresh | channel-keys | channel-free | channel-hard |
|---|---:|---:|---:|---:|---:|---:|
| Users by OS | 39.15 | 19.95 | 19.25 | 20.53 | 22.41 | 18.94 |
| Users by agent | 42.63 | 19.93 | 20.13 | 19.18 | 19.04 | 19.29 |
| Users by language | 49.87 | 21.83 | 21.03 | 19.89 | 21.41 | 20.64 |
| Users by campaign source | 13.97 | 8.57 | 9.19 | 8.67 | 10.55 | 8.84 |
| Top titles by users | 329.45 | 135.95 | 145.64 | 126.33 | 145.82 | 125.42 |
| Country and OS | 24.98 | 23.68 | 22.99 | 20.41 | 21.92 | 21.90 |
| Minor version and OS | 24.87 | 27.08 | 25.84 | 27.85 | 28.25 | 27.73 |
| Original URL and search engine | 108.30 | 111.98 | 119.00 | 88.14 | 118.04 | 98.52 |
| Distinct original URLs | 100.96 | 90.11 | 87.32 | 62.71 | 87.48 | 78.49 |
| Distinct titles | 133.55 | 91.61 | 90.34 | 89.22 | 95.67 | 85.53 |
| Distinct campaigns | 7.73 | 2.05 | 2.10 | 1.95 | 3.44 | 2.11 |
| Distinct client addresses | 30.89 | 10.57 | 11.23 | 10.46 | 10.95 | 10.86 |
| Referer contains www. | 107.92 | 32.65 | 31.13 | 44.22 | 46.63 | 31.66 |
| Original URL starts with https:// | 28.54 | 5.80 | 5.98 | 26.70 | 24.86 | 7.31 |

[Drivers](reclaimOther48-drivers.sha256) · [Evidence](reclaimOther48-evidence.sha256)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [reclaimOther48-a-load](reclaimOther48-a-load.csv) | 142 | 0 | 1,968 | 18 | 52,231 | 49,641 | [Before](reclaimOther48-a-load-start.txt) · [After](reclaimOther48-a-load-end.txt) |
| [reclaimOther48-b-load](reclaimOther48-b-load.csv) | 31 | 0 | 1,284 | 13 | 35,117 | 35,383 | [Before](reclaimOther48-b-load-start.txt) · [After](reclaimOther48-b-load-end.txt) |
