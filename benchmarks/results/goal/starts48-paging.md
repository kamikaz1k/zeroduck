## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [starts48-a-load](starts48-a-load.csv) | 618 | 0 | 7,564 | 34 | 209,638 | 206,286 | [Before](starts48-a-load-start.txt) · [After](starts48-a-load-end.txt) |
| [starts48-b-load](starts48-b-load.csv) | 70 | 0 | 6,053 | 30 | 142,003 | 138,091 | [Before](starts48-b-load-start.txt) · [After](starts48-b-load-end.txt) |
