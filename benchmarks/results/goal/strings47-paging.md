## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [strings47-a-load](strings47-a-load.csv) | 754 | 821 | 4,373 | 21 | 89,428 | 87,350 | [Before](strings47-a-load-start.txt) · [After](strings47-a-load-end.txt) |
| [strings47-b-load](strings47-b-load.csv) | 111 | 205 | 3,719 | 20 | 68,656 | 69,891 | [Before](strings47-b-load-start.txt) · [After](strings47-b-load-end.txt) |
