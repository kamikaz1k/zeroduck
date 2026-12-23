## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [index48-a-load](index48-a-load.csv) | 1,726 | 3,850 | 11,172 | 60 | 250,091 | 235,621 | [Before](index48-a-load-start.txt) · [After](index48-a-load-end.txt) |
| [index48-b-load](index48-b-load.csv) | 2,249 | 1,378 | 6,515 | 37 | 158,230 | 156,880 | [Before](index48-b-load-start.txt) · [After](index48-b-load-end.txt) |
