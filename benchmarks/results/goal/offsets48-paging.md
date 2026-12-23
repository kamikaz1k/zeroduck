## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [offsets48-a-load](offsets48-a-load.csv) | 509 | 199 | 13,212 | 77 | 312,331 | 305,750 | [Before](offsets48-a-load-start.txt) · [After](offsets48-a-load-end.txt) |
| [offsets48-b-load](offsets48-b-load.csv) | 166 | 0 | 12,430 | 66 | 294,039 | 286,329 | [Before](offsets48-b-load-start.txt) · [After](offsets48-b-load-end.txt) |
