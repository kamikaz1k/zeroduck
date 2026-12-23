## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [counter48-a-load](counter48-a-load.csv) | 108 | 0 | 13,392 | 64 | 415,524 | 408,286 | [Before](counter48-a-load-start.txt) · [After](counter48-a-load-end.txt) |
| [counter48-b-load](counter48-b-load.csv) | 267 | 129 | 12,507 | 59 | 343,087 | 335,494 | [Before](counter48-b-load-start.txt) · [After](counter48-b-load-end.txt) |
