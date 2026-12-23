## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [noise48-a-load](noise48-a-load.csv) | 209 | 0 | 4,856 | 45 | 66,046 | 64,854 | [Before](noise48-a-load-start.txt) · [After](noise48-a-load-end.txt) |
| [noise48-b-load](noise48-b-load.csv) | 127 | 0 | 5,283 | 35 | 100,901 | 97,466 | [Before](noise48-b-load-start.txt) · [After](noise48-b-load-end.txt) |
