## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [cycle48-a-load](cycle48-a-load.csv) | 42 | 0 | 9,925 | 68 | 241,828 | 235,119 | [Before](cycle48-a-load-start.txt) · [After](cycle48-a-load-end.txt) |
| [cycle48-b-load](cycle48-b-load.csv) | 286 | 210 | 8,672 | 56 | 191,889 | 188,753 | [Before](cycle48-b-load-start.txt) · [After](cycle48-b-load-end.txt) |
