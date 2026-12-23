# Reclaiming byte-key storage between different queries

The Apple guest ran 18 queries per pass and 24 passes per engine. One block contains two consecutive passes per reader, using a new session at the start of each pair. Each of six blocks per direction assigns a different seat to each reader. Every ordered pair occurs exactly once within those blocks. B reverses the query list and the seat pattern. A single eight-thread DuckDB runs throughout each direction. Its warmup answers match the archived results. Every timed row is checked.

The CLI reader starts afresh on every call. The four channel variants use separate coordinators and the same v47 query code. Fresh uses new mappings. Keys retains previously allocated record pages. Free offers the same pages for reclamation with MADV_FREE. Hard immediately discards them with MADV_DONTNEED. All variants discard slots and rankings, open the inputs and compute the result anew. The two retained variants are for one trusted client.

Elapsed times include setup, execution, output and cleanup. Session shutdown is charged to the final query of the second pass. Summed time uses independent medians by query. Pass ratios use the totals for each round. Gap is time above half the DuckDB sum. A positive saving vs Fresh favors the indicated reader. Each two-pass session counts once in the session comparison.

| Order | Reader | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× | Session vs Fresh | Session saving ms | Sessions won |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | v47 | 2.667× | 2.185× | 4728.88 | 10330.96 | -436.60 | 2.250× | 6/12 | 1.022× | +243.78 | 4/6 |
| A | channel-fresh | 2.617× | 1.949× | 5299.45 | 10330.96 | +133.97 | 1.692× | 4/12 | 1.000× | +0.00 | 0/6 |
| A | channel-keys | 2.067× | 1.933× | 5343.78 | 10330.96 | +178.30 | 1.822× | 5/12 | 1.183× | +2248.54 | 4/6 |
| A | channel-free | 2.183× | 1.859× | 5558.59 | 10330.96 | +393.11 | 1.707× | 5/12 | 0.979× | -321.88 | 3/6 |
| A | channel-hard | 2.370× | 1.860× | 5553.67 | 10330.96 | +388.19 | 1.681× | 5/12 | 1.108× | +1384.13 | 5/6 |
| B | v47 | 2.822× | 2.300× | 4010.48 | 9223.27 | -601.16 | 2.263× | 10/12 | 0.836× | -1769.18 | 2/6 |
| B | channel-fresh | 3.127× | 2.226× | 4143.78 | 9223.27 | -467.86 | 2.275× | 7/12 | 1.000× | +0.00 | 0/6 |
| B | channel-keys | 1.616× | 2.123× | 4344.52 | 9223.27 | -267.12 | 1.959× | 6/12 | 0.754× | -3398.88 | 2/6 |
| B | channel-free | 1.508× | 1.946× | 4739.83 | 9223.27 | +128.19 | 2.017× | 6/12 | 0.768× | -2942.88 | 2/6 |
| B | channel-hard | 2.024× | 1.848× | 4991.83 | 9223.27 | +380.20 | 1.568× | 4/12 | 0.761× | -2931.59 | 1/6 |
| Both | v47 | 2.665× | 2.158× | 4341.68 | 9369.24 | -342.94 | 2.263× | 16/24 | 0.992× | -163.48 | 6/12 |
| Both | channel-fresh | 2.841× | 2.078× | 4509.64 | 9369.24 | -174.98 | 1.916× | 11/24 | 1.000× | +0.00 | 0/12 |
| Both | channel-keys | 1.652× | 1.953× | 4796.58 | 9369.24 | +111.96 | 1.910× | 11/24 | 1.012× | -278.34 | 6/12 |
| Both | channel-free | 1.569× | 1.902× | 4926.60 | 9369.24 | +241.98 | 1.840× | 11/24 | 0.870× | -1704.33 | 5/12 |
| Both | channel-hard | 2.133× | 1.816× | 5159.78 | 9369.24 | +475.16 | 1.625× | 9/24 | 0.923× | -994.63 | 6/12 |

## Memory and CPU per pass

RSS is the median of the largest reader RSS after a reply in each pass. Reclaimable pages can still count. A CLI reader has already exited. CPU, system time, read bytes and faults include the guest cgroup during calls. They omit final shutdown. A dash in the last column means the process continues or already exited.

| Reader | Pass | Total ms | Median vs DuckDB | CPU ms | System ms | Reads MiB | Faults | RSS MiB | Exit ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| duck | 1 | 11042.20 | 1.000× | 81710.7 | 23536.3 | 3165.3 | 1,213,643 | 1807.9 | — |
| duck | 2 | 11429.11 | 1.000× | 82346.4 | 26088.7 | 3052.5 | 1,150,191 | 1741.8 | — |
| v47 | 1 | 4613.90 | 2.352× | 27849.0 | 6426.6 | 1404.8 | 1,328,203 | — | — |
| v47 | 2 | 5941.97 | 2.233× | 39463.9 | 8805.5 | 1204.9 | 1,328,690 | — | — |
| channel-fresh | 1 | 5984.49 | 1.916× | 34645.8 | 9415.8 | 1672.7 | 1,324,390 | 0.1 | — |
| channel-fresh | 2 | 4918.81 | 1.920× | 32797.6 | 7104.9 | 1272.9 | 1,323,438 | 0.1 | 0.21 |
| channel-keys | 1 | 4720.73 | 2.147× | 28554.4 | 6483.7 | 1466.3 | 1,064,636 | 510.4 | — |
| channel-keys | 2 | 6969.43 | 1.693× | 38004.0 | 9894.5 | 1662.1 | 1,063,626 | 510.5 | 20.42 |
| channel-free | 1 | 6256.41 | 2.295× | 38176.8 | 13764.5 | 1851.0 | 1,329,414 | 510.4 | — |
| channel-free | 2 | 6311.36 | 1.691× | 39240.7 | 11370.6 | 1719.5 | 1,327,606 | 510.5 | 17.27 |
| channel-hard | 1 | 6121.37 | 1.540× | 40035.3 | 10573.5 | 1177.5 | 1,324,572 | 0.1 | — |
| channel-hard | 2 | 5756.82 | 1.681× | 36918.1 | 8946.1 | 1355.8 | 1,322,720 | 0.1 | 0.43 |

## Per-query medians in milliseconds

| Query | duck | v47 | channel-fresh | channel-keys | channel-free | channel-hard |
|---|---:|---:|---:|---:|---:|---:|
| NYC taxi | 109.14 | 58.27 | 41.93 | 86.47 | 83.59 | 51.01 |
| Hits regions | 16.42 | 10.44 | 8.20 | 35.81 | 34.99 | 12.90 |
| SF10 lineitem | 328.54 | 143.74 | 107.67 | 182.18 | 191.59 | 135.85 |
| Q2 count | 62.18 | 6.38 | 4.97 | 30.44 | 32.14 | 9.76 |
| Q8 grouped count | 60.14 | 4.91 | 4.44 | 31.01 | 34.37 | 7.94 |
| URL nonempty | 130.69 | 46.52 | 32.75 | 45.77 | 62.67 | 35.20 |
| Title nonempty | 247.56 | 103.40 | 75.51 | 111.20 | 150.82 | 98.81 |
| Model nonempty | 7.96 | 2.19 | 1.67 | 28.78 | 33.41 | 5.43 |
| Q37 URL ranking | 93.16 | 40.03 | 33.44 | 42.61 | 42.92 | 40.58 |
| Q38 Title ranking | 48.27 | 16.31 | 15.29 | 22.27 | 20.28 | 19.48 |
| Q5 distinct users | 521.68 | 221.83 | 149.87 | 250.06 | 221.83 | 227.65 |
| Q6 distinct phrases | 559.26 | 363.73 | 305.14 | 362.80 | 351.65 | 455.26 |
| Q13 phrase ranking | 777.35 | 443.33 | 438.64 | 363.53 | 431.96 | 477.52 |
| Q21 URL contains | 2933.56 | 1315.10 | 1364.95 | 1419.78 | 1508.30 | 1546.37 |
| Q9 distinct users by region | 791.94 | 410.43 | 510.05 | 531.15 | 445.44 | 581.61 |
| Q11 distinct users by model | 193.64 | 75.37 | 99.61 | 80.14 | 78.90 | 117.24 |
| Q14 distinct users by phrase | 1454.78 | 590.23 | 787.78 | 627.67 | 629.32 | 728.58 |
| Q15 engine and phrase ranking | 1032.97 | 489.48 | 527.74 | 544.92 | 572.42 | 608.60 |

[Drivers](reclaimMain48-drivers.sha256) · [Evidence](reclaimMain48-evidence.sha256)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [reclaimMain48-a-load](reclaimMain48-a-load.csv) | 4,940 | 4,980 | 75,425 | 130 | 923,596 | 914,788 | [Before](reclaimMain48-a-load-start.txt) · [After](reclaimMain48-a-load-end.txt) |
| [reclaimMain48-b-load](reclaimMain48-b-load.csv) | 11,808 | 13,556 | 41,750 | 96 | 873,661 | 856,530 | [Before](reclaimMain48-b-load-start.txt) · [After](reclaimMain48-b-load-end.txt) |
