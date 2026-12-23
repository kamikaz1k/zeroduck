## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [bank48-a-load](bank48-a-load.csv) | 1,147 | 332 | 17,344 | 77 | 508,053 | 505,149 | [Before](bank48-a-load-start.txt) · [After](bank48-a-load-end.txt) |
| [bank48-b-load](bank48-b-load.csv) | 275 | 225 | 14,412 | 65 | 462,766 | 455,427 | [Before](bank48-b-load-start.txt) · [After](bank48-b-load-end.txt) |
