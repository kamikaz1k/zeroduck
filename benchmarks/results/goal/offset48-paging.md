## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [offset48-a-load](offset48-a-load.csv) | 64 | 0 | 4,498 | 26 | 90,142 | 87,824 | [Before](offset48-a-load-start.txt) · [After](offset48-a-load-end.txt) |
| [offset48-b-load](offset48-b-load.csv) | 58 | 0 | 4,262 | 27 | 87,095 | 86,294 | [Before](offset48-b-load-start.txt) · [After](offset48-b-load-end.txt) |
