## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [append48-a-load](append48-a-load.csv) | 60 | 0 | 4,933 | 45 | 155,312 | 152,358 | [Before](append48-a-load-start.txt) · [After](append48-a-load-end.txt) |
| [append48-b-load](append48-b-load.csv) | 58 | 0 | 5,579 | 41 | 147,741 | 145,235 | [Before](append48-b-load-start.txt) · [After](append48-b-load-end.txt) |
