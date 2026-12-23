## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [combined48-a-load](combined48-a-load.csv) | 181 | 0 | 7,881 | 69 | 191,080 | 186,258 | [Before](combined48-a-load-start.txt) · [After](combined48-a-load-end.txt) |
| [combined48-b-load](combined48-b-load.csv) | 138 | 115 | 11,555 | 76 | 259,169 | 254,456 | [Before](combined48-b-load-start.txt) · [After](combined48-b-load-end.txt) |
