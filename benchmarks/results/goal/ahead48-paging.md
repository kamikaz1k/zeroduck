## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [ahead48-a-load](ahead48-a-load.csv) | 96 | 458 | 8,447 | 33 | 190,127 | 187,707 | [Before](ahead48-a-load-start.txt) · [After](ahead48-a-load-end.txt) |
| [ahead48-b-load](ahead48-b-load.csv) | 330 | 0 | 7,454 | 29 | 154,507 | 151,600 | [Before](ahead48-b-load-start.txt) · [After](ahead48-b-load-end.txt) |
