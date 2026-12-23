## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [blend48-a-load](blend48-a-load.csv) | 53 | 0 | 7,218 | 39 | 174,057 | 169,923 | [Before](blend48-a-load-start.txt) · [After](blend48-a-load-end.txt) |
| [blend48-b-load](blend48-b-load.csv) | 107 | 200 | 8,671 | 43 | 221,982 | 218,869 | [Before](blend48-b-load-start.txt) · [After](blend48-b-load-end.txt) |
