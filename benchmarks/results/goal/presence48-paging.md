## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [presence48-a-load](presence48-a-load.csv) | 378 | 0 | 8,901 | 50 | 177,953 | 174,704 | [Before](presence48-a-load-start.txt) · [After](presence48-a-load-end.txt) |
| [presence48-b-load](presence48-b-load.csv) | 250 | 0 | 8,561 | 52 | 186,109 | 181,475 | [Before](presence48-b-load-start.txt) · [After](presence48-b-load-end.txt) |
