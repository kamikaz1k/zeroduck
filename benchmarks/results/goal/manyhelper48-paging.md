## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [manyhelper48-a-load](manyhelper48-a-load.csv) | 1,318 | 686 | 7,198 | 39 | 200,119 | 198,595 | [Before](manyhelper48-a-load-start.txt) · [After](manyhelper48-a-load-end.txt) |
| [manyhelper48-b-load](manyhelper48-b-load.csv) | 2,177 | 2,296 | 6,824 | 43 | 197,085 | 194,643 | [Before](manyhelper48-b-load-start.txt) · [After](manyhelper48-b-load-end.txt) |
