## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [fused48-a-load](fused48-a-load.csv) | 116 | 88 | 12,077 | 63 | 253,744 | 249,870 | [Before](fused48-a-load-start.txt) · [After](fused48-a-load-end.txt) |
| [fused48-b-load](fused48-b-load.csv) | 238 | 0 | 12,405 | 59 | 296,835 | 291,260 | [Before](fused48-b-load-start.txt) · [After](fused48-b-load-end.txt) |
