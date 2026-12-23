## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [quiet48-a-load](quiet48-a-load.csv) | 526 | 511 | 12,665 | 56 | 222,974 | 220,342 | [Before](quiet48-a-load-start.txt) · [After](quiet48-a-load-end.txt) |
| [quiet48-b-load](quiet48-b-load.csv) | 297 | 311 | 11,661 | 50 | 235,392 | 228,133 | [Before](quiet48-b-load-start.txt) · [After](quiet48-b-load-end.txt) |
