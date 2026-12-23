## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [head48-a-load](head48-a-load.csv) | 20 | 0 | 2,863 | 16 | 63,063 | 61,494 | [Before](head48-a-load-start.txt) · [After](head48-a-load-end.txt) |
| [head48-b-load](head48-b-load.csv) | 294 | 26 | 4,647 | 24 | 132,450 | 129,290 | [Before](head48-b-load-start.txt) · [After](head48-b-load-end.txt) |
