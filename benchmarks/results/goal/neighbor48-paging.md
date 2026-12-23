## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [neighbor48-a-load](neighbor48-a-load.csv) | 389 | 0 | 11,036 | 59 | 344,724 | 341,045 | [Before](neighbor48-a-load-start.txt) · [After](neighbor48-a-load-end.txt) |
| [neighbor48-b-load](neighbor48-b-load.csv) | 221 | 0 | 10,524 | 53 | 293,471 | 287,942 | [Before](neighbor48-b-load-start.txt) · [After](neighbor48-b-load-end.txt) |
