## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [host48-a-load](host48-a-load.csv) | 18 | 0 | 7,462 | 11 | 42,773 | 44,313 | [Before](host48-a-load-start.txt) · [After](host48-a-load-end.txt) |
| [host48-b-load](host48-b-load.csv) | 61 | 0 | 4,186 | 8 | 61,101 | 58,706 | [Before](host48-b-load-start.txt) · [After](host48-b-load-end.txt) |
