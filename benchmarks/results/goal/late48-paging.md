## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [late48-a-load](late48-a-load.csv) | 111 | 0 | 4,847 | 36 | 69,003 | 66,157 | [Before](late48-a-load-start.txt) · [After](late48-a-load-end.txt) |
| [late48-b-load](late48-b-load.csv) | 288 | 454 | 7,089 | 82 | 238,245 | 234,108 | [Before](late48-b-load-start.txt) · [After](late48-b-load-end.txt) |
