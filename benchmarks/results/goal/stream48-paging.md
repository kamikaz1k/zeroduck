## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [stream48-a-load](stream48-a-load.csv) | 89 | 0 | 5,458 | 37 | 180,662 | 179,627 | [Before](stream48-a-load-start.txt) · [After](stream48-a-load-end.txt) |
| [stream48-b-load](stream48-b-load.csv) | 76 | 0 | 4,775 | 31 | 147,072 | 145,052 | [Before](stream48-b-load-start.txt) · [After](stream48-b-load-end.txt) |
