## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [read48-a-load](read48-a-load.csv) | 176 | 0 | 7,054 | 30 | 145,195 | 142,845 | [Before](read48-a-load-start.txt) · [After](read48-a-load-end.txt) |
| [read48-b-load](read48-b-load.csv) | 58 | 0 | 8,230 | 23 | 127,088 | 123,953 | [Before](read48-b-load-start.txt) · [After](read48-b-load-end.txt) |
