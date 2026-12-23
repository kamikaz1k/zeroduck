## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [gap47-a-load](gap47-a-load.csv) | 1,152 | 237 | 6,175 | 38 | 150,118 | 145,760 | [Before](gap47-a-load-start.txt) · [After](gap47-a-load-end.txt) |
| [gap47-b-load](gap47-b-load.csv) | 247 | 129 | 7,793 | 30 | 192,784 | 190,112 | [Before](gap47-b-load-start.txt) · [After](gap47-b-load-end.txt) |
