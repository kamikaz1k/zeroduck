## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [first48-a-load](first48-a-load.csv) | 183 | 0 | 1,977 | 15 | 35,080 | 35,466 | [Before](first48-a-load-start.txt) · [After](first48-a-load-end.txt) |
| [first48-b-load](first48-b-load.csv) | 115 | 0 | 2,129 | 17 | 34,059 | 33,771 | [Before](first48-b-load-start.txt) · [After](first48-b-load-end.txt) |
