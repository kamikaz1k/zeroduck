## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [carry48-a-load](carry48-a-load.csv) | 21 | 0 | 5,840 | 28 | 31,294 | 35,277 | [Before](carry48-a-load-start.txt) · [After](carry48-a-load-end.txt) |
| [carry48-b-load](carry48-b-load.csv) | 148 | 0 | 2,718 | 24 | 33,266 | 31,005 | [Before](carry48-b-load-start.txt) · [After](carry48-b-load-end.txt) |
