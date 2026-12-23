## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [repeatindex48-a-load](repeatindex48-a-load.csv) | 32 | 0 | 3,969 | 23 | 89,657 | 88,570 | [Before](repeatindex48-a-load-start.txt) · [After](repeatindex48-a-load-end.txt) |
| [repeatindex48-b-load](repeatindex48-b-load.csv) | 17 | 0 | 4,027 | 28 | 88,440 | 86,097 | [Before](repeatindex48-b-load-start.txt) · [After](repeatindex48-b-load-end.txt) |
