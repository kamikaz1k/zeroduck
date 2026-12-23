## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [balanced47-a-load](balanced47-a-load.csv) | 6,159 | 6,004 | 11,868 | 127 | 288,283 | 285,280 | [Before](balanced47-a-load-start.txt) · [After](balanced47-a-load-end.txt) |
| [balanced47-b-load](balanced47-b-load.csv) | 3,112 | 3,132 | 8,556 | 113 | 232,165 | 224,929 | [Before](balanced47-b-load-start.txt) · [After](balanced47-b-load-end.txt) |
| [balanced47-swap-a-load](balanced47-swap-a-load.csv) | 3,904 | 4,212 | 10,334 | 159 | 321,042 | 319,657 | [Before](balanced47-swap-a-load-start.txt) · [After](balanced47-swap-a-load-end.txt) |
| [balanced47-swap-b-load](balanced47-swap-b-load.csv) | 1,021 | 1,094 | 7,590 | 107 | 194,961 | 188,376 | [Before](balanced47-swap-b-load-start.txt) · [After](balanced47-swap-b-load-end.txt) |
